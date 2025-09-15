# 🗳️ Advanced Voting System API

A comprehensive, enterprise-grade voting system built with **FastAPI** featuring voter management, candidate registration, weighted voting, and advanced analytics.

## 🚀 Features

### 📊 Core Voting System
- **Voter Management**: Complete CRUD operations with age validation (18+)
- **Candidate Registration**: Political party system with unique IDs
- **Secure Voting**: Prevents duplicate voting and validates eligibility
- **Real-time Results**: Live vote counting and election results

### 🎯 Advanced Features
- **Weighted Voting**: Profile-based vote weighting (1.0x - 1.5x multiplier)
- **Enhanced Leaderboard**: Rankings with percentages and tie handling
- **Winner Detection**: Automatic winner determination with tie support
- **Vote Timeline**: Chronological voting history with timestamps
- **Range Queries**: Time-based vote filtering and analytics

## 🛠️ Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **Pydantic**: Data validation using Python type annotations
- **Uvicorn**: Lightning-fast ASGI server
- **Docker**: Containerized deployment
- **Python 3.11+**: Latest Python features

## 📋 API Endpoints

### 👥 Voter Management
```http
POST   /api/voters           # Create new voter
GET    /api/voters           # List all voters
GET    /api/voters/{id}      # Get specific voter
PUT    /api/voters/{id}      # Update voter info
DELETE /api/voters/{id}      # Delete voter
```

### 🏛️ Candidate Management
```http
POST   /api/candidates       # Register candidate
GET    /api/candidates       # List all candidates
GET    /api/candidates/{party} # Filter by political party
```

### 🗳️ Voting System
```http
POST   /api/votes           # Cast standard vote
POST   /api/votes/weighted  # Cast weighted vote (profile-based)
```

### 📊 Results & Analytics
```http
GET    /api/results                    # Basic election results
GET    /api/results/leaderboard        # Enhanced rankings with percentages
GET    /api/results/winner             # Winner detection (handles ties)
```

### 📅 Timeline & History
```http
GET    /api/votes/timeline             # Complete voting timeline
GET    /api/votes/timeline/{id}        # Candidate-specific timeline
GET    /api/votes/range                # Time-filtered vote queries
GET    /api/votes/range/all            # All votes in time range
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker (optional)

### Local Development

1. **Clone and navigate:**
   ```bash
   cd py_fast_api
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Access the API:**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Docker Deployment

1. **Build and run:**
   ```bash
   docker compose up --build
   ```

2. **Access at:** http://localhost:8000

## 📝 Usage Examples

### Creating a Voter
```bash
curl -X POST "http://localhost:8000/api/voters" \
  -H "Content-Type: application/json" \
  -d '{
    "voter_id": 1,
    "name": "Alice Johnson",
    "age": 25,
    "profile_updated": true
  }'
```

### Registering a Candidate
```bash
curl -X POST "http://localhost:8000/api/candidates" \
  -H "Content-Type: application/json" \
  -d '{
    "candidate_id": 1,
    "name": "John Smith",
    "party": "Democratic"
  }'
```

### Casting a Weighted Vote
```bash
curl -X POST "http://localhost:8000/api/votes/weighted" \
  -H "Content-Type: application/json" \
  -d '{
    "voter_id": 1,
    "candidate_id": 1
  }'
```

### Getting Election Results
```bash
curl "http://localhost:8000/api/results/leaderboard"
```

### Time-Based Vote Queries
```bash
curl "http://localhost:8000/api/votes/range?candidate_id=1&from_time=2025-09-15T18:00:00"
```

## 🎯 Key Features Explained

### Weighted Voting System
- **Standard Vote**: 1.0x weight for basic profiles
- **Enhanced Vote**: 1.5x weight for updated profiles
- Encourages voter engagement and profile completion

### Timeline Analytics
- **Timestamps**: ISO format timestamps for every vote
- **Vote Order**: Sequential numbering for audit trails
- **Range Queries**: Filter votes by time periods
- **Candidate Filtering**: Track specific candidate momentum

### Winner Detection
- **Tie Handling**: Returns all candidates with equal top votes
- **Smart Messaging**: Different messages for various scenarios
- **No Vote Scenario**: Handles elections with zero votes

### Enhanced Leaderboard
- **Ranking System**: Proper 1st, 2nd, 3rd place rankings
- **Vote Percentages**: Automatic percentage calculations
- **Tie Rankings**: Same votes receive same rank
- **Statistics**: Total votes and candidate counts

## 🔒 Security Features

- **Age Validation**: Ensures voters are 18+ years old
- **Duplicate Prevention**: Prevents duplicate voter/candidate IDs
- **Vote Validation**: Prevents double voting
- **Input Validation**: Comprehensive data validation with Pydantic
- **Error Handling**: Detailed error messages and status codes

## 📊 Data Models

### Voter
```json
{
  "voter_id": 1,
  "name": "Alice Johnson",
  "age": 25,
  "has_voted": false,
  "profile_updated": true
}
```

### Candidate
```json
{
  "candidate_id": 1,
  "name": "John Smith",
  "party": "Democratic",
  "votes": 2.5
}
```

### Vote Timeline Entry
```json
{
  "vote_id": 1,
  "voter_id": 1,
  "candidate_id": 1,
  "candidate_name": "John Smith",
  "timestamp": "2025-09-15T18:30:45.123456",
  "vote_order": 1,
  "vote_weight": 1.5
}
```

## 🧪 Testing

### Manual Testing with Postman
1. Import the API endpoints from `/docs`
2. Follow the usage examples above
3. Test error scenarios (invalid data, duplicates)

### Validation Checklist
- ✅ Create voters with different ages
- ✅ Test age validation (under 18)
- ✅ Register multiple candidates
- ✅ Cast votes and check results
- ✅ Test weighted voting scenarios
- ✅ Verify timeline functionality
- ✅ Test range queries with different time periods

## 🐳 Docker Configuration

### Dockerfile
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose
```yaml
services:
  fastapi-api:
    build: .
    ports:
      - "8000:8000"
    restart: unless-stopped
```

## 📈 Performance Features

- **In-Memory Storage**: Fast data access for development/demo
- **Async Endpoints**: Non-blocking request handling
- **Efficient Filtering**: Optimized timeline and range queries
- **Lightweight**: Minimal dependencies and fast startup

## 🔮 Future Enhancements

The system is designed to be extensible. Potential additions:
- Database integration (PostgreSQL, MongoDB)
- Authentication and authorization
- Real-time WebSocket updates
- Advanced cryptographic voting
- Blockchain integration
- Mobile API endpoints

## 📜 License

This project is part of the HackTheAI preliminaries competition template.

## 🤝 Contributing

This is a competition template project. Feel free to extend and modify for your needs.

## 📞 Support

For issues or questions:
1. Check the interactive API docs at `/docs`
2. Review the examples in this README
3. Test with the provided endpoints

---

**Built with ❤️ using FastAPI** • **Ready for production deployment** • **Competition-grade voting system**
