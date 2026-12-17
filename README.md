# Jobstreet & JobsDB jobs scraper (Python) - Malaysia, Singapore, Philippines, Indonesia, Hong Kong, Thailand job ads API

Scrape job ads from **my.jobstreet.com, sg.jobstreet.com, ph.jobstreet.com, id.jobstreet.com, hk.jobsdb.com and th.jobsdb.com** with Python, using the [Jobstreet & JobsDB Jobs Scraper](https://apify.com/rel8ble/jobstreet-jobsdb-scraper) on Apify. Pass keywords, locations and filters (or search URLs copied from the sites); get back one clean JSON row per job: title, company, location, salary as written and as numbers with the currency, work type, on-site/hybrid/remote, classification, listing date and URL, plus the full description and company profile if you want them.

> Disclosure: I built this actor; it's a paid tool on Apify ($0.80 per 1,000 jobs).

It reads the same JSON the websites load, over plain HTTP (no browser, no login), 100 jobs per request. The sites show at most 550 jobs for any one search; the actor splits big searches by category, sub-category, work type and work arrangement and merges them without duplicates, so a search listing 19,533 jobs returned 17,881 in testing (92%), and 5,250 Malaysian accountant jobs took 56 seconds.

## Why use it

- **Hiring-signal lead generation across South-East Asia and Hong Kong.** A company in Selangor advertising for five accounts executives is a prospect for accounting software. Run your keywords daily with `postedWithinDays: 1` and push new ads, with the company website attached, to your CRM.
- **Recruitment market mapping.** `company` vs `advertiserName` tells you whether an ad is a direct employer or an agency.
- **Salary benchmarking in local currency.** `salaryMin` / `salaryMax` / `salaryCurrency` (MYR, SGD, PHP, IDR, HKD, THB, or USD where the ad says so) parsed from the ads that publish pay.
- **Offshoring and remote-hiring research.** The Philippines site lists many remote roles paid in USD; filter with `workArrangements: ["remote"]`.
- **Job boards and aggregators.** Stable job ids for deduplication, no 550-job cutoff.

## Quick start (Python)

```bash
pip install "apify-client>=3"
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")

run = client.actor("rel8ble/jobstreet-jobsdb-scraper").call(run_input={
    "country": "SG",
    "searchQueries": ["software engineer", "devops engineer"],
    "postedWithinDays": 7,
    "maxItems": 200,
})

for job in client.dataset(run.default_dataset_id).iterate_items():
    print(job["company"], "|", job["title"], "|", job["location"], "|", job.get("salaryText"))
```

Get your token at https://console.apify.com/settings/integrations.

## Quick start (Node.js)

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/jobstreet-jobsdb-scraper').call({
    country: 'HK',
    searchQueries: ['accountant'],
    locations: ['Central and Western District'],
    workTypes: ['fulltime'],
    salaryMin: 30000,
    salaryType: 'monthly',
    sort: 'date',
    maxItems: 0,          // 0 = everything, deep search goes past the 550 cap
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.map((j) => `${j.company}: ${j.title} (${j.location})`));
```

## Full example: hiring-signal and salary report

[`example.py`](example.py) pulls this week's ads for your keywords in one country, writes `jobstreet_jobs.csv`, and prints the companies hiring the most, how many ads come from agencies, the remote/hybrid share, and the published monthly salary range in the local currency.

```bash
pip install -r requirements.txt
set APIFY_TOKEN=<YOUR_APIFY_TOKEN>        # export APIFY_TOKEN=... on macOS/Linux
python example.py PH "virtual assistant" "customer service"
```

## What the input accepts

| Field | Default | Description |
|---|---|---|
| `country` | `MY` | `MY`, `SG`, `PH`, `ID` (Jobstreet), `HK`, `TH` (JobsDB). One country per run |
| `searchQueries` | - | Keywords, one search each. Empty = all jobs matching the filters |
| `locations` | whole country | As the site writes them: `Kuala Lumpur`, `Selangor`, `Metro Manila`, `Jakarta Raya`, `Bangkok` |
| `classification` | `any` | One of the 30 categories, e.g. `Information & Communication Technology`; via API also `"Accounting > Payroll"` or an id |
| `workTypes` | all | `fulltime`, `parttime`, `contract`, `casual` |
| `workArrangements` | all | `onsite`, `hybrid`, `remote` |
| `postedWithinDays` | 0 (any) | 1, 3, 7, 14, 31 |
| `salaryMin` / `salaryMax` | 0 | In local currency, in the unit set by `salaryType` (`monthly`, `annual`, `hourly`) |
| `sort` | `relevance` | `relevance` or `date` |
| `maxItems` | 100 | Max jobs per search; 0 = all |
| `deepSearch` | true | Split searches above 550 jobs so nothing is cut off |
| `includeDetails` | false | Full description, expiry, screening questions, company profile (one extra request per job) |
| `startUrls` | - | Search URLs, job URLs or bare job ids from any of the six sites |

## Sample output

A real row from a 13 Oct 2026 run (`software engineer`, Singapore, details on; long texts trimmed):

```json
{
  "id": "95236588",
  "title": "Software Engineer (Full stack with Automation)",
  "company": "HOPE Technik Pte Ltd",
  "advertiserName": "HOPE Technik Pte Ltd",
  "location": "Teban Gardens, West Region",
  "area": "West Region",
  "countryCode": "SG",
  "workType": "Full time",
  "workArrangement": "On-site",
  "isRemote": false,
  "salaryText": "$4,500 – $6,000 per month",
  "salaryMin": 4500,
  "salaryMax": 6000,
  "salaryCurrency": "SGD",
  "salaryPeriod": "month",
  "classification": "Information & Communication Technology",
  "subclassification": "Engineering - Software",
  "teaser": "Seeking a potential software engineer interested in working on a wide range of projects across different industries!",
  "listedAt": "2026-10-13T07:07:06Z",
  "isSponsored": false,
  "url": "https://sg.jobstreet.com/job/95236588",
  "site": "sg.jobstreet.com",
  "country": "Singapore",
  "isVerifiedAdvertiser": true,
  "companyWebsite": "http://www.hopetechnik.com",
  "companyIndustry": "Science & Research",
  "companySize": "51-100 employees",
  "companyPerks": ["Medical", "Miscellaneous allowance", "Education support", "Sports (e.g. Gym)"],
  "sourceQuery": "software engineer",
  "position": 3
}
```

Fill rates on a 17,881-job test run (`admin`, all of Indonesia): id, title, company, location, work type, work arrangement, classification, listing date and URL 100%; advertiser id 95%; company profile link 52%; salary text 38%; parsed salary numbers 37%; bullet points 13%. With details on (162 jobs, Singapore and Thailand): description and status 100%; company industry 64%; screening questions 62%; company website 38%. A field the site does not publish is `null`, never guessed.

## Price and limits

- **$0.80 per 1,000 jobs**, no start fee, no charge per search. Failed requests, duplicates, expired job URLs and empty searches are never charged. 100 jobs = $0.08; every accountant job in Malaysia (about 5,250) = $4.20. Apify's free plan includes $5 of monthly credit, about 6,000 jobs.
- **550 jobs per single search** is the sites' own limit; deep search works around it (92% on the largest test). Slices still above 550 after every split are fetched in both sort orders and counted in the run summary.
- **One country per run** for keyword searches; `startUrls` can mix the six sites.
- Results come from the English version of each site; ads written in Bahasa Indonesia, Thai or Chinese are returned as written.
- Fewer than half of all ads publish a salary; the rest keep the salary numbers `null`.

Store page: https://apify.com/rel8ble/jobstreet-jobsdb-scraper

## More scrapers

Related scrapers by the same author (pay per result, run on your own Apify account):

- [SEEK Jobs Scraper & API - Australia & NZ Jobs, Salaries](https://apify.com/rel8ble/seek-jobs-scraper) ([Python/Node examples](https://github.com/Rel8ble/seek-jobs-scraper-python))
- [Remote Jobs Scraper & Aggregator - Remote OK, WWR, Himalayas](https://apify.com/rel8ble/remote-jobs-aggregator) ([Python/Node examples](https://github.com/Rel8ble/remote-jobs-scraper-python))
- [ATS Jobs API & Scraper - Greenhouse, Lever, Workday, Ashby](https://apify.com/rel8ble/ats-job-boards-scraper) ([Python/Node examples](https://github.com/Rel8ble/greenhouse-lever-ashby-jobs-scraper-python))
- [Oracle HCM & Eightfold Jobs Scraper - Rippling, Jobvite, Gem](https://apify.com/rel8ble/enterprise-ats-jobs-scraper)
- [Dice.com Jobs Scraper - US Tech Jobs, Salaries & Skills API](https://apify.com/rel8ble/dice-jobs-scraper)
- [Reed.co.uk Jobs Scraper - UK Jobs, Salaries & Recruiters API](https://apify.com/rel8ble/reed-jobs-scraper)
- [XING Jobs Scraper - DACH Job Ads, Salaries & Hiring API](https://apify.com/rel8ble/xing-jobs-scraper)
- [Welcome to the Jungle Scraper & API - WTTJ Jobs, Salaries](https://apify.com/rel8ble/welcome-to-the-jungle-scraper)
- [Y Combinator Scraper & API - YC Companies & Founders](https://apify.com/rel8ble/yc-companies-scraper) ([Python/Node examples](https://github.com/Rel8ble/yc-companies-api-python))
- [Website Contact Details Scraper & Email Extractor - Phones](https://apify.com/rel8ble/website-contact-extractor) ([Python/Node examples](https://github.com/Rel8ble/website-contact-scraper-python))

All 160+ scrapers: [apify.com/rel8ble](https://apify.com/rel8ble) and the [rel8ble catalog](https://github.com/Rel8ble/rel8ble-scrapers-mcp).

## License

MIT for the code in this repo. The actor itself is a paid service on Apify.
