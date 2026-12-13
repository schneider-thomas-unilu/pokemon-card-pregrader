# PokéView operating cost estimate

**Rates checked on 30 November 2026.** Budget **€9.09 per month for 1,000 photo analyses** using one EU server, paid Gemini, and PokéWallet Free. At the published January 2027 Gemini rates, the same workload costs **€12.19 per month**. Figures are before applicable taxes.

## Gemini API

PokéView defaults to `gemini-3.8-flash`. This estimate uses Google's Standard paid tier and assumes **2,000 input tokens** for the photo and prompt and **500 billed output tokens**, including thinking tokens, per analysis. [Google Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.8-flash)

| Period | Input per million tokens | Output per million tokens | Cost per analysis |
|---|---:|---:|---:|
| Through 31 December 2026 | $0.75 | $3.75 | $0.003375 |
| From 1 January 2027 | $1.50 | $7.50 | $0.006750 |

The current calculation is `(2,000 × $0.75 + 500 × $3.75) ÷ 1,000,000`. The table assumes one billed Gemini call per analysis. Actual token use, retries, and calls to the fallback model can change the bill. Photos rejected by the local quality checks do not reach Gemini.

## Hosting

The example deployment uses one Hetzner Cloud CX23 in Germany for the existing Docker Compose frontend and backend. The published monthly cap is **€5.49** for the server plus **€0.50** for a public IPv4 address, for **€5.99 per month** before VAT. This assumes the server stays allocated all month. PokéView has no separate database or persistent photo store. Server throughput at the volumes below has not been measured. [Hetzner EU server price table](https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/) · [Hetzner IP pricing](https://docs.hetzner.com/general/infrastructure-and-availability/ipv4-pricing/)

## PokéWallet

| Plan | Monthly fee | Requests per hour | Requests per day |
|---|---:|---:|---:|
| Free | €0 | 100 | 1,000 |
| Pro | €20 | 5,000 | 50,000 |

Free includes the catalog and raw Cardmarket and TCGplayer prices used by PokéView. The backend usually makes two calls for a language-aware lookup, one for the set catalog and one for the card search. An English fallback can add a third. At two to three calls per review, Free covers approximately **33–50 reviews per hour** and **333–500 per day** before other API use. Peak usage matters even when monthly totals are low. [PokéWallet plans and limits](https://pokewallet.io/pricing)

## Monthly scenarios

All rows assume one server. Gemini's USD charges are converted at **€1 = US$1.0894**, the ECB reference rate on 30 November 2026. The 10,000-review scenario budgets PokéWallet Pro for extra quota during peaks. [ECB exchange rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html)

| Analyses per month | Hosting | PokéWallet | Gemini through Dec 2026 | Total through Dec 2026 | Total from Jan 2027 |
|---|---:|---:|---:|---:|---:|
| 100 | €5.99 | €0 Free | €0.31 | **€6.30** | **€6.61** |
| 1,000 | €5.99 | €0 Free | €3.10 | **€9.09** | **€12.19** |
| 10,000 | €5.99 | €20 Pro | €30.98 | **€56.97** | **€87.95** |

The estimates cover Gemini, hosting, and PokéWallet. Domain registration, backups, taxes, labor, and optional graded-price data from Pokémon Price Tracker are outside this budget.
