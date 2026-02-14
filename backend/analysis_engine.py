import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import io

def analyze_and_plot(csv_file, target_col):
    try:
        # Load data from the file-like object
        df = pd.read_csv(csv_file).fillna(0)
        if df.empty:
            raise ValueError("Uploaded CSV is empty.")

        # Encode categorical variables
        le = LabelEncoder()
        for col in df.select_dtypes(include=['object']):
            df[col] = le.fit_transform(df[col].astype(str))
        
        # Define X and y
        if target_col not in df.columns:
            raise ValueError(f"Target column '{target_col}' not found in CSV. Available columns: {list(df.columns)}")
        
        X = df.drop(columns=[target_col])
        y = df[target_col]
        
        # Quick Random Forest
        if y.nunique() < 20:
            model = RandomForestClassifier()
        else:
            model = RandomForestRegressor()
        
        model.fit(X, y)
        
        # Get Top 3 Features
        feat_importances = pd.Series(model.feature_importances_, index=X.columns)
        top_feats = feat_importances.nlargest(3)
        
        # Plotting Style
        plt.style.use('dark_background')
        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        
        # Plot
        top_feats.plot(kind='barh', color='#00ffcc', ax=ax, edgecolor='white')
        
        # Styling
        ax.set_title(f"Key Drivers of {target_col}", fontsize=20, color='white', fontweight='bold')
        ax.tick_params(colors='white', labelsize=12)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_color('white')
        ax.spines['left'].set_color('white')
        
        # Save to Byte Stream
        img_bytes = io.BytesIO()
        plt.savefig(img_bytes, format='png', transparent=True, bbox_inches='tight', dpi=150)
        plt.close()
        img_bytes.seek(0)
        
        return top_feats.to_dict(), img_bytes

    except Exception as e:
        print(f"Analysis Error: {e}")
        return {}, None
