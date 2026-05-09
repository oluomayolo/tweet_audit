import os
import json
import time
import pandas as pd
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("No Groq API key found. Check your .env file.")

client = Groq(api_key=GROQ_API_KEY)

TWITTER_USERNAME = "luludgaf"
TWEETS_FILE      = "tweets.js"
OUTPUT_FILE      = "output/flagged_tweets.csv"
BATCH_SIZE       = 25
DELAY_SECONDS    = 5

CRITERIA = """
You are a professional social media content auditor.

Analyse each tweet below and flag it for deletion if it meets ANY of these rules:
1. Contains excessive profanity or aggressive language directed at a person
2. Promotes or hypes a specific crypto project with price predictions
3. Contains a personal attack or callout of another user
4. Expresses an extreme political or religious opinion in a reactive way
5. Contains begging for follows, retweets, or engagement
6. Reads as an angry rant or contains threatening language
7. Would be embarrassing if seen by a brand manager or potential employer

For each tweet respond with ONLY this exact format, one result per line:
TWEET_ID|FLAG|REASON

Where:
- TWEET_ID is the tweet's id
- FLAG is either YES or NO
- REASON is a brief one sentence explanation (only if FLAG is YES, else leave blank)

Example output:
1234567890|YES|Contains aggressive language directed at another user
0987654321|NO|
"""


def load_tweets(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    content = content.replace('window.YTD.tweets.part0 = ', '', 1)
    raw_tweets = json.loads(content)
    tweets = []

    for item in raw_tweets:
        tweet      = item.get('tweet', {})
        tweet_id   = tweet.get('id', '')
        full_text  = tweet.get('full_text', '')
        created_at = tweet.get('created_at', '')

        if not tweet_id or not full_text:
            continue
        if full_text.startswith('RT @'):
            continue

        tweets.append({
            'id':         tweet_id,
            'text':       full_text,
            'created_at': created_at,
            'url':        f'https://twitter.com/{TWITTER_USERNAME}/status/{tweet_id}'
        })

    print(f"Loaded {len(tweets)} original tweets (retweets excluded)")
    return tweets


def make_batches(tweets, batch_size):
    for i in range(0, len(tweets), batch_size):
        yield tweets[i:i + batch_size]


def analyse_batch(batch):
    tweet_lines = ""
    for tweet in batch:
        clean_text = tweet['text'].replace('\n', ' ')
        tweet_lines += f"{tweet['id']}: {clean_text}\n"

    prompt = f"{CRITERIA}\n\nTweets to analyse:\n{tweet_lines}"

    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content
        except Exception as e:
            wait_time = 30 * (attempt + 1)
            print(f"  Rate limit hit. Waiting {wait_time}s before retry {attempt + 1}/3...")
            time.sleep(wait_time)

    print("  Skipping batch after 3 failed attempts.")
    return ""


def parse_response(response_text, tweet_lookup):
    flagged = []
    lines   = response_text.strip().split('\n')

    for line in lines:
        line = line.strip()
        if not line or '|' not in line:
            continue

        parts    = line.split('|')
        if len(parts) < 2:
            continue

        tweet_id = parts[0].strip()
        flag     = parts[1].strip().upper()
        reason   = parts[2].strip() if len(parts) > 2 else ''

        if flag == 'YES' and tweet_id in tweet_lookup:
            tweet = tweet_lookup[tweet_id]
            flagged.append({
                'tweet_id':   tweet_id,
                'url':        tweet['url'],
                'created_at': tweet['created_at'],
                'text':       tweet['text'],
                'reason':     reason,
                'deleted':    'NO'
            })

    return flagged


def save_csv(flagged_tweets, output_path):
    os.makedirs('output', exist_ok=True)

    if not flagged_tweets:
        print("No tweets were flagged.")
        return

    df = pd.DataFrame(flagged_tweets)
    df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"\nDone! {len(flagged_tweets)} tweets flagged.")
    print(f"Results saved to: {output_path}")


def main():
    tweets       = load_tweets(TWEETS_FILE)
    tweet_lookup = {t['id']: t for t in tweets}
    all_flagged  = []
    batches      = list(make_batches(tweets, BATCH_SIZE))
    total        = len(batches)

    print(f"\nAnalysing {len(tweets)} tweets in {total} batches...\n")

    for i, batch in enumerate(batches, 1):
        print(f"Processing batch {i}/{total}...")
        response_text = analyse_batch(batch)
        flagged       = parse_response(response_text, tweet_lookup)
        all_flagged.extend(flagged)
        print(f"  → {len(flagged)} flagged in this batch")

        if i < total:
            time.sleep(DELAY_SECONDS)

    save_csv(all_flagged, OUTPUT_FILE)


if __name__ == "__main__":
    main()