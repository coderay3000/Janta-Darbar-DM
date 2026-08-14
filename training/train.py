"""
Training Foundation Script for Janta Darbar AI.
Architected for future fine-tuning of multilingual Transformers (IndicBERT, XLM-RoBERTa, MiniLM).
Day 1: Structural foundation and data splitting pipeline (Fine-tuning executed on GPU in Phase 3).
"""

import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, Tuple

# Ensure project root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import pandas as pd
from sklearn.model_selection import train_test_split

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("janta_darbar.training")


def load_dataset(data_path: Path = config.DATA_RAW_DIR / "synthetic_grievances.json") -> pd.DataFrame:
    """Load raw dataset from JSON or CSV."""
    logger.info(f"Loading grievance dataset from {data_path}...")
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found at {data_path}")

    if data_path.suffix == ".json":
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        df = pd.DataFrame(data)
    elif data_path.suffix == ".csv":
        df = pd.read_csv(data_path)
    else:
        raise ValueError(f"Unsupported file format: {data_path.suffix}")

    logger.info(f"Loaded {len(df)} records across categories: {df['category'].unique().tolist()}")
    return df


def prepare_data_splits(
    df: pd.DataFrame, 
    test_size: float = 0.2, 
    val_size: float = 0.1, 
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split dataset into stratified Train, Validation, and Test sets."""
    # First split train+val and test
    train_val_df, test_df = train_test_split(
        df, 
        test_size=test_size, 
        stratify=df["category"], 
        random_state=random_state
    )

    # Split train and val
    val_ratio_adjusted = val_size / (1.0 - test_size)
    train_df, val_df = train_test_split(
        train_val_df, 
        test_size=val_ratio_adjusted, 
        stratify=train_val_df["category"], 
        random_state=random_state
    )

    logger.info(f"Splits prepared - Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    return train_df, val_df, test_df


def save_processed_splits(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame):
    """Save processed splits to data/processed."""
    train_df.to_csv(config.DATA_PROCESSED_DIR / "train.csv", index=False)
    val_df.to_csv(config.DATA_PROCESSED_DIR / "val.csv", index=False)
    test_df.to_csv(config.DATA_PROCESSED_DIR / "test.csv", index=False)
    logger.info(f"Saved processed dataset splits to {config.DATA_PROCESSED_DIR}")


def run_training_pipeline_scaffold():
    """
    Day-1 Training Scaffold:
    1. Loads dataset
    2. Performs stratified train/val/test split
    3. Saves splits to data/processed
    4. Outlines Phase 3 Transformer fine-tuning pipeline
    """
    logger.info("Starting Janta Darbar AI Training Foundation Pipeline...")
    df = load_dataset()
    train_df, val_df, test_df = prepare_data_splits(df)
    save_processed_splits(train_df, val_df, test_df)

    logger.info(
        "Day 1 Training Foundation complete. "
        "Full local Transformer fine-tuning (IndicBERT/XLM-R) scheduled for Phase 3 on dedicated GPU."
    )


if __name__ == "__main__":
    run_training_pipeline_scaffold()
