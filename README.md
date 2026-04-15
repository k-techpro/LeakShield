# LeakShield

LeakShield is a cybersecurity-themed breach exposure checking web application.

## Features

- Cyber vault intro screen
- Home page for breach analysis
- Analysis phase screen
- Result dashboard
- Manual safety guidance
- Real breach API support using Have I Been Pwned
- Demo fallback mode if API key is not added

## Project Pages

- `/` -> Intro page
- `/home` -> Main home page
- `/analysis` -> Analysis animation page
- `/result` -> Result page
- `/manual-help` -> Manual protection page

## API Endpoint

- `POST /api/check-breach`

### Request Body

```json
{
  "email": "example@gmail.com"
}