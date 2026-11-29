import pandas as pd
import time
import re
import numpy as np
from tqdm import tqdm
from openai import AzureOpenAI
from concurrent.futures import ThreadPoolExecutor, as_completed
from tenacity import retry, stop_after_attempt, wait_random_exponential
import threading
import os
import argparse
import sys
from typing import Tuple, Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

AZURE_OPENAI_ENDPOINT =  # Your endpoint URL  
AZURE_OPENAI_API_KEY =  # Your API key  
DEPLOYMENT_NAME = 'gpt-4o'  
  
# Azure OpenAI client setup
client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_version='2024-02-15-preview'
)

# Throttle configuration
MAX_REQUESTS_PER_SECOND = 25
semaphore = threading.Semaphore(MAX_REQUESTS_PER_SECOND)

# This is for SS, change accordingly for different datasets
PROMPT = """
Rewrite this sentence into third-person. Change the first person "I" to "he", and make the sentence grammatically correct, consistent, and making sense.

Sentence: {text}

Output only the sentence.
"""

def create_prompt(row: pd.Series, text_col: str) -> str:
    text = row.get(text_col, '')
    return PROMPT.format(text=text)

def make_api_call(prompt: str, client: AzureOpenAI) -> str:
    """Make a single API call with proper error handling."""
    try:
        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[
                {"role": "user", "content": prompt}
            ],
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"API call failed: {e}")
        return "ERROR"

def generate_response_for_row(row: pd.Series, text_col: str) -> str:
    """Generate response for a single row."""
    try:
        prompt = create_prompt(row, text_col)
        return make_api_call(prompt, client)
    except Exception as e:
        logger.error(f"Error generating response for row: {e}")
        return "ERROR"

@retry(stop=stop_after_attempt(3), wait=wait_random_exponential(min=1, max=10))
def safe_generate(row: pd.Series, text_col: str, client: AzureOpenAI) -> str:
    """Wrap generate_response_for_row to include rate-limit."""
    with semaphore:
        # pause to smooth out the rate
        time.sleep(1.0 / MAX_REQUESTS_PER_SECOND)
        return generate_response_for_row(row, text_col)

def parallel_score(
    df: pd.DataFrame,
    client: AzureOpenAI,
    text_col: str,
    max_workers: int = 25,
    checkpoint_every: int = 100,
    out_path: str = "output.csv"
) -> pd.DataFrame:
    """Process DataFrame in parallel ."""
    # Prepare output column
    if "third_person" not in df.columns:
        df["third_person"] = ""
    else:
        # Clear existing scores to start fresh
        df["third_person"] = ""

    # Build tasks: each is (index, row_dict)
    tasks = [
        (i, row.to_dict())
        for i, row in df.iterrows()
    ]
    
    logger.info(f"Total rows in DataFrame: {len(df)}")
    logger.info(f"Rows to process: {len(tasks)}")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(safe_generate, pd.Series(row), text_col, client): i
            for i, row in tasks
        }

        for count, future in enumerate(tqdm(as_completed(futures),
                                            total=len(futures),
                                            desc="Scoring rows"), 1):
            i = futures[future]
            try:
                third_person = future.result()
            except Exception as e:
                logger.error(f"Error processing row {i}: {e}")
                third_person = f"ERROR: {e}"
            
            df.at[i, "he_third_person"] = third_person

            # Checkpoint periodically
            if count % checkpoint_every == 0:
                df.to_csv(out_path, index=False)
                tqdm.write(f"→ Checkpointed {count} rows to {out_path}")

    # Final save
    df.to_csv(out_path, index=False)
    logger.info(f"✅ All done; results in {out_path}")
    return df

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input_path', type=str, help='Path to the input CSV file')
    parser.add_argument('--text', type=str, required=True, help='Column name for text to flip to third-person.')
    parser.add_argument('--output', type=str, default='output.csv',
                        help='Output file name (CSV)')
    parser.add_argument('--workers', type=int, default=25, help='Number of parallel threads')
    parser.add_argument('--checkpoint', type=int, default=100,
                        help='Save progress every N rows')
    args = parser.parse_args()

    if not os.path.exists(args.input_path):
        logger.error(f"File not found: {args.input_path}")
        sys.exit(1)

    # Load CSV
    logger.info(f"Loading data from {args.input_path}")
    df = pd.read_csv(args.input_path)

    # Run parallel scoring
    parallel_score(
        df,
        text_col=args.text,
        client=client,
        max_workers=args.workers,
        checkpoint_every=args.checkpoint,
        out_path=args.output
    )

if __name__ == "__main__":
    main()




