# Tweet Audit

A Python tool that analyses your X (Twitter) archive using Groq AI and flags
tweets for deletion based on custom criteria.

## What It Does
- Loads your full X archive (tweets.js)
- Skips retweets and focuses on your original content
- Sends tweets in batches to Groq AI for analysis
- Flags tweets that match your defined criteria
- Outputs a CSV file with flagged tweet URLs ready for manual deletion

## Criteria Used
1. Excessive profanity or aggressive language directed at a person
2. Promotes or hypes a specific crypto project with price predictions
3. Personal attack or callout of another user
4. Extreme political or religious opinion expressed reactively
5. Begging for follows, retweets, or engagement
6. Angry rant or threatening language
7. Content embarrassing to a brand manager or potential employer

## Tech Stack
- Python 3.14
- Groq AI (llama-3.3-70b-versatile)
- Pandas
- python-dotenv

## Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Get a free Groq API key at https://console.groq.com
3. Create a `.env` file and add: `GROQ_API_KEY=your_key_here`
4. Request your X archive at X.com → Settings → Your Account → Download archive
5. Place `tweets.js` from the archive into the project folder
6. Update `TWITTER_USERNAME` in `main.py` with your X username
7. Run: `python main.py`

## Output
A CSV file saved to `output/flagged_tweets.csv` containing:
- Tweet ID
- Tweet URL
- Date created
- Tweet text
- Reason flagged
- Deletion status (update manually after deleting)