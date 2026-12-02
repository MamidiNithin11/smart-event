# Apache JMeter Load Test Results

## Test Environment

- Date: 2026-12-02
- Operating system: Windows
- Application: Smart Event
- API server: FastAPI with Uvicorn
- API base URL: `http://127.0.0.1:8000`
- Java: Temurin OpenJDK 25.0.5.1 LTS
- Apache JMeter: 5.6.3
- Database: Neon/PostgreSQL for database-backed API endpoints
- Redis cache: Disabled with `ENABLE_REDIS_CACHE=false`
- Redis HTTP rate limiting: Not implemented

## Server and API Setup

The FastAPI server was started from the repository root with:

```powershell
npm run api
```

The server listened on port `8000`.

The following smoke checks passed:

| Endpoint | Method | Expected | Result |
|---|---|---|---|
| `/health` | GET | HTTP 200 | Passed |
| `/api/events/published` | GET | HTTP 200 | Passed |
| `/api/events/completed` | GET | HTTP 200 | Passed |
| `/api/venues/` | GET | HTTP 200 | Passed |

## JMeter Implementation

Two JMeter test plans were created.

### 1. Health Endpoint Test

Test plan: [smart-event-health-load.jmx](smart-event-health-load.jmx)

Configuration:

- Endpoint: `GET http://127.0.0.1:8000/health`
- Concurrent users: 50
- Ramp-up time: 5 seconds
- Loops per user: 10
- Total requests: 500
- HTTP success assertion: 200

Execution command:

```powershell
New-Item -ItemType Directory -Force -Path .\load-tests\results | Out-Null
jmeter -n -t .\load-tests\smart-event-health-load.jmx -l .\load-tests\results\health-results.jtl -e -o .\load-tests\results\health-report
```

Raw results: [health-results.jtl](results/health-results.jtl)  
HTML report: [health-report/index.html](results/health-report/index.html)

### 2. Public REST API Test

Test plan: [smart-event-rest-apis-load.jmx](smart-event-rest-apis-load.jmx)  
Endpoint distribution: [endpoints.csv](endpoints.csv)

Configuration:

- Concurrent users: 50
- Ramp-up time: 5 seconds
- Loops per user: 10
- Total requests: 500
- HTTP success assertion: 200

Endpoint distribution:

| Endpoint | Requests |
|---|---:|
| `GET /api/events/published` | 167 |
| `GET /api/events/completed` | 167 |
| `GET /api/venues/` | 166 |

Execution command:

```powershell
New-Item -ItemType Directory -Force -Path .\load-tests\results | Out-Null
jmeter -n -t .\load-tests\smart-event-rest-apis-load.jmx -l .\load-tests\results\rest-apis-results.jtl -e -o .\load-tests\results\rest-apis-report
```

Raw results: [rest-apis-results.jtl](results/rest-apis-results.jtl)  
HTML report: [rest-apis-report/index.html](results/rest-apis-report/index.html)

## Health Endpoint Results

JMeter aggregate summary:

| Metric | Result |
|---|---:|
| Total requests | 500 |
| Average response time | 2 ms |
| Minimum response time | 0 ms |
| Maximum response time | 55 ms |
| Throughput | 101.4 requests/sec |
| Errors | 0 (0.00%) |
| HTTP 429 responses | 0 |
| Test duration | 5 seconds |

## REST API Results

JMeter aggregate summary:

| Metric | Result |
|---|---:|
| Total requests | 500 |
| Average response time | 5230 ms |
| Minimum response time | 998 ms |
| Maximum response time | 11569 ms |
| Throughput | 8.5 requests/sec |
| Errors | 0 (0.00%) |
| HTTP 429 responses | 0 |
| Test duration | 58 seconds |

### Results by Endpoint

| Endpoint | Requests | Average | Minimum | Maximum | Throughput | Errors |
|---|---:|---:|---:|---:|---:|---:|
| `GET /api/events/published` | 167 | 4802.66 ms | 998 ms | 11569 ms | 2.86 requests/sec | 0 |
| `GET /api/events/completed` | 167 | 5876.31 ms | 1285 ms | 7870 ms | 2.86 requests/sec | 0 |
| `GET /api/venues/` | 166 | 5009.93 ms | 1351 ms | 9216 ms | 2.85 requests/sec | 0 |

## HTTP 429 and Redis Observations

No HTTP 429 responses were observed in either test.

Redis was available only as a cache configuration for this project and was disabled during testing (`ENABLE_REDIS_CACHE=false`). The inspected application code has no Redis-backed middleware or threshold that rejects API requests with HTTP 429. Therefore:

- JMeter successfully verified response time, throughput, and error behavior.
- JMeter did not verify Redis rate limiting.
- HTTP 429 behavior and its threshold cannot be measured until a real Redis-backed rate limiter is implemented.
- The database-backed test showed substantial latency and should be repeated with more controlled database and server conditions before being used for formal performance targets.

## Conclusions

The `/health` endpoint provides a fast, reliable baseline for JMeter and handled 500 requests with no errors.

The three public database-backed endpoints handled all 500 requests with no HTTP or JMeter assertion errors, but response times were much higher, averaging 4.8 to 5.9 seconds per endpoint under 50 concurrent users.

The tested configuration does not demonstrate rate limiting. A future JMeter test for Redis HTTP 429 behavior should use one endpoint, a known Redis key strategy, a documented limit/window, and response counting by HTTP status code.
