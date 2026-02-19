
import os
import json
import pickle
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sentence_transformers import SentenceTransformer
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight

# --- CONFIG ---
LOOKBACK = 3  # Number of past reports to consider for Temporal model
EMBED_DIM = 384 # all-MiniLM-L6-v2 dimension
HIDDEN_DIM = 64
NUM_CLASSES = 4 # Low, Medium, High, Critical
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRANSCRIPTS_PATH = os.path.join(os.path.dirname(BASE_DIR), "archive", "dataset", "transcripts.json")

# --- DAY LABELS (HEURISTIC GROUND TRUTH) ---
DAY_LABELS = {
    "day_1": 0, "day_2": 1, "day_3": 1, "day_4": 2, "day_5": 3, 
    "day_6": 0, "day_7": 2, "day_8": 2, "day_9": 0, "day_10": 0,
    "day_11": 2, "day_12": 3, "day_13": 0, "day_14": 1, "day_15": 2,
    "day_16": 1, "day_17": 1, "day_18": 2, "day_19": 0, "day_20": 0,
    "day_21": 1, "day_22": 0, "day_23": 0, "day_24": 2, "day_25": 1,
    "day_26": 1, "day_27": 1, "day_28": 2, "day_29": 0, "day_30": 0,
    "day_31": 1, "day_32": 0, "day_33": 3, "day_34": 1, "day_35": 1,
    "day_36": 0, "day_37": 3, "day_38": 2, "day_39": 0, "day_40": 0,
    "day_41": 1, "day_42": 2, "day_43": 2, "day_44": 0, "day_45": 0,
    "day_46": 1, "day_47": 2, "day_48": 1, "day_49": 2, "day_50": 3,
    "day_51": 1, "day_52": 1, "day_53": 0, "day_54": 0, "day_55": 1,
    "day_56": 0, "day_57": 0, "day_58": 2, "day_59": 0, "day_60": 0
}

# --- MODEL 1: STATIC CLASSIFIER (For Cold Start / No History) ---
class StaticRiskClassifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, num_classes):
        super(StaticRiskClassifier, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, num_classes)
        )
    def forward(self, x):
        return self.net(x)

# --- MODEL 2: TEMPORAL GRU MODEL (For Established Context) ---
class TemporalRiskGRU(nn.Module):
    def __init__(self, input_dim, hidden_dim, num_classes):
        super(TemporalRiskGRU, self).__init__()
        self.gru = nn.GRU(input_dim, hidden_dim, batch_first=True, num_layers=1)
        self.fc = nn.Linear(hidden_dim, num_classes)
        self.dropout = nn.Dropout(0.2)
        
    def forward(self, x):
        _, h_n = self.gru(x)
        out = self.dropout(h_n[-1])
        out = self.fc(out)
        return out

def prepare_data():
    with open(TRANSCRIPTS_PATH, 'r') as f:
        transcripts = json.load(f)
    
    print("Encoding transcripts with SBERT...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    sorted_days = sorted(transcripts.keys(), key=lambda x: int(x.split('_')[1]))
    
    day_embeddings = {day: model.encode(transcripts[day]['script']) for day in sorted_days}
    
    # Static Data (1:1)
    X_static = np.array([day_embeddings[d] for d in sorted_days])
    y_static = np.array([DAY_LABELS.get(d, 0) for d in sorted_days])
    
    # Temporal Data (Lookback)
    X_temp = []
    y_temp = []
    for i in range(LOOKBACK, len(sorted_days) + 1):
        window = [day_embeddings[d] for d in sorted_days[i-LOOKBACK:i]]
        X_temp.append(window)
        y_temp.append(DAY_LABELS.get(sorted_days[i-1], 0))
    
    return X_static, y_static, np.array(X_temp), np.array(y_temp)

def train_hybrid():
    print("="*60)
    print("  HYBRID RISK ENGINE: Training Session (V5.0)")
    print("  Rectifies: Cold-Start Sensitivity (Sequential vs Static)")
    print("="*60)
    
    X_s, y_s, X_t, y_t = prepare_data()
    
    # 1. Train Static Classifier
    print("\n[Stage 1/2] Training Static Classifier...")
    train_model(StaticRiskClassifier(EMBED_DIM, HIDDEN_DIM, NUM_CLASSES), X_s, y_s, 'risk_static_v5.pt')
    
    # 2. Train Temporal GRU
    print("\n[Stage 2/2] Training Temporal GRU...")
    train_model(TemporalRiskGRU(EMBED_DIM, HIDDEN_DIM, NUM_CLASSES), X_t, y_t, 'risk_temporal_v5.pt')

    metadata = {
        'model_type': 'Hybrid Inference Gateway (V5.0)',
        'lookback_threshold': LOOKBACK,
        'models': {
            'static': 'risk_static_v5.pt',
            'temporal': 'risk_temporal_v5.pt'
        },
        'label_mapping': {0: 'Low', 1: 'Medium', 2: 'High', 3: 'Critical'}
    }
    with open(os.path.join(BASE_DIR, 'risk_model_metadata.json'), 'w') as f:
        json.dump(metadata, f, indent=2)
    print("\n✓ HYBRID GATEWAY TRAINING COMPLETE")

def train_model(model, X, y, filename):
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.15, random_state=42)
    X_train_t = torch.FloatTensor(X_train)
    y_train_t = torch.LongTensor(y_train)
    X_val_t = torch.FloatTensor(X_val)
    y_val_t = torch.LongTensor(y_val)
    
    class_weights = compute_class_weight('balanced', classes=np.unique(y), y=y)
    criterion = nn.CrossEntropyLoss(weight=torch.FloatTensor(class_weights))
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    loader = DataLoader(TensorDataset(X_train_t, y_train_t), batch_size=8, shuffle=True)
    
    for epoch in range(40):
        model.train()
        for bx, by in loader:
            optimizer.zero_grad()
            loss = criterion(model(bx), by)
            loss.backward()
            optimizer.step()
        
        if epoch % 10 == 0:
            model.eval()
            with torch.no_grad():
                val_acc = (model(X_val_t).argmax(1) == y_val_t).sum().item() / y_val_t.size(0)
                print(f"Epoch {epoch} | Val Acc: {val_acc:.2f}")
                
    torch.save(model.state_dict(), os.path.join(BASE_DIR, filename))

if __name__ == "__main__":
    train_hybrid()
