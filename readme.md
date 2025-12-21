Ledgerly

Run container:
docker compose build --no-cache
docker compose up

Run tests:
Inside the docker on /app
pytest

API Mapping
id → [string] code
createdAt → [string] creation_date
amount → [Decimal] amount (negative if type=expense)
type → [String] type

The amount is always a positive Decimal that will then be converted to a negative amount if the transaction is "Expense" 

