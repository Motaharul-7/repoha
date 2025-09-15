from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import uvicorn
from datetime import datetime

app = FastAPI(title="Voting System API", version="1.0.0")

# In-memory storage
voters_db: Dict[int, dict] = {}
candidates_db: Dict[int, dict] = {}
votes_db: Dict[int, int] = {}  # voter_id -> candidate_id mapping
vote_timeline: List[dict] = []  # chronological list of all votes with timestamps

class VoterCreate(BaseModel):
    voter_id: int = Field(..., description="Unique voter ID")
    name: str = Field(..., description="Voter name")
    age: int = Field(..., ge=18, le=150, description="Voter age (must be 18 or older)")
    profile_updated: bool = Field(default=False, description="Whether voter has updated their profile")

class VoterResponse(BaseModel):
    voter_id: int
    name: str
    age: int
    has_voted: bool
    profile_updated: bool = False

class VotersListResponse(BaseModel):
    voters: List[VoterResponse]

class VoterUpdate(BaseModel):
    name: str = Field(..., description="Updated voter name")
    age: int = Field(..., ge=18, le=150, description="Updated voter age (must be 18 or older)")
    profile_updated: bool = Field(default=True, description="Mark profile as updated")

class CandidateCreate(BaseModel):
    candidate_id: int = Field(..., description="Unique candidate ID")
    name: str = Field(..., description="Candidate name")
    party: str = Field(..., description="Political party")

class CandidateResponse(BaseModel):
    candidate_id: int
    name: str
    party: str
    votes: int

class CandidatesListResponse(BaseModel):
    candidates: List[CandidateResponse]

class VoteCreate(BaseModel):
    voter_id: int = Field(..., description="ID of the voter casting the vote")
    candidate_id: int = Field(..., description="ID of the candidate being voted for")

class VoteResponse(BaseModel):
    message: str
    voter_id: int
    candidate_id: str
    candidate_name: str

class ElectionResults(BaseModel):
    total_votes: int
    results: List[CandidateResponse]

class LeaderboardEntry(BaseModel):
    rank: int
    candidate_id: int
    name: str
    party: str
    votes: int
    vote_percentage: float

class LeaderboardResponse(BaseModel):
    total_votes: int
    total_candidates: int
    leaderboard: List[LeaderboardEntry]

class WinnerResponse(BaseModel):
    is_tie: bool
    max_votes: int
    winners: List[CandidateResponse]
    message: str

class VoteTimelineEntry(BaseModel):
    vote_id: int
    voter_id: int
    candidate_id: int
    candidate_name: str
    timestamp: str
    vote_order: int

class TimelineResponse(BaseModel):
    candidate_id: int
    candidate_name: str
    total_votes: int
    timeline: List[VoteTimelineEntry]

class WeightedVoteCreate(BaseModel):
    voter_id: int = Field(..., description="ID of the voter casting the vote")
    candidate_id: int = Field(..., description="ID of the candidate being voted for")

class WeightedVoteResponse(BaseModel):
    message: str
    voter_id: int
    candidate_id: str
    candidate_name: str
    vote_weight: float
    profile_status: str

class RangeVoteQuery(BaseModel):
    candidate_id: int
    candidate_name: str
    total_votes_in_range: int
    date_range: str
    votes: List[VoteTimelineEntry]

@app.post("/api/voters", response_model=VoterResponse, status_code=201)
async def create_voter(voter: VoterCreate):
    """Create a new voter in the voting system"""
    
    # Check for duplicate ID
    if voter.voter_id in voters_db:
        raise HTTPException(
            status_code=409,
            detail=f"voter with id: {voter.voter_id} already exists"
        )
    
    # Create new voter
    new_voter = {
        "voter_id": voter.voter_id,
        "name": voter.name,
        "age": voter.age,
        "has_voted": False,
        "profile_updated": voter.profile_updated
    }
    
    voters_db[voter.voter_id] = new_voter
    
    return new_voter

@app.get("/api/voters/{voter_id}", response_model=VoterResponse)
async def get_voter(voter_id: int):
    """Get voter information by ID"""
    if voter_id not in voters_db:
        raise HTTPException(
            status_code=404,
            detail=f"Voter with id: {voter_id} not found"
        )
    
    return voters_db[voter_id]

@app.get("/api/voters", response_model=VotersListResponse)
async def list_all_voters():
    """Get all voters in the system"""
    voters_list = list(voters_db.values())
    return {"voters": voters_list}

@app.put("/api/voters/{voter_id}", response_model=VoterResponse)
async def update_voter(voter_id: int, voter_update: VoterUpdate):
    """Update voter information by ID"""
    if voter_id not in voters_db:
        raise HTTPException(
            status_code=404,
            detail=f"Voter with id: {voter_id} not found"
        )
    
    # Update voter data
    voters_db[voter_id]["name"] = voter_update.name
    voters_db[voter_id]["age"] = voter_update.age
    voters_db[voter_id]["profile_updated"] = voter_update.profile_updated
    
    return voters_db[voter_id]

@app.delete("/api/voters/{voter_id}")
async def delete_voter(voter_id: int):
    """Delete voter by ID"""
    if voter_id not in voters_db:
        raise HTTPException(
            status_code=404,
            detail=f"Voter with id: {voter_id} not found"
        )
    
    deleted_voter = voters_db.pop(voter_id)
    return {"message": f"Voter with id: {voter_id} has been deleted", "deleted_voter": deleted_voter}

@app.post("/api/candidates", response_model=CandidateResponse, status_code=201)
async def register_candidate(candidate: CandidateCreate):
    """Register a new candidate for the election"""
    
    # Check for duplicate ID
    if candidate.candidate_id in candidates_db:
        raise HTTPException(
            status_code=409,
            detail=f"Candidate with id: {candidate.candidate_id} already exists"
        )
    
    # Create new candidate with 0 votes
    new_candidate = {
        "candidate_id": candidate.candidate_id,
        "name": candidate.name,
        "party": candidate.party,
        "votes": 0
    }
    
    candidates_db[candidate.candidate_id] = new_candidate
    
    return new_candidate

@app.get("/api/candidates", response_model=CandidatesListResponse)
async def list_all_candidates():
    """Get all candidates in the system"""
    candidates_list = list(candidates_db.values())
    return {"candidates": candidates_list}

@app.get("/api/candidates/{party}", response_model=CandidatesListResponse)
async def list_candidates_by_party(party: str):
    """Get candidates filtered by political party"""
    filtered_candidates = [
        candidate for candidate in candidates_db.values() 
        if candidate["party"].lower() == party.lower()
    ]
    return {"candidates": filtered_candidates}

@app.post("/api/votes", response_model=VoteResponse, status_code=201)
async def cast_vote(vote: VoteCreate):
    """Cast a vote for a candidate"""
    
    # Check if voter exists
    if vote.voter_id not in voters_db:
        raise HTTPException(
            status_code=404,
            detail=f"Voter with id: {vote.voter_id} not found"
        )
    
    # Check if candidate exists
    if vote.candidate_id not in candidates_db:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with id: {vote.candidate_id} not found"
        )
    
    # Check if voter has already voted
    if vote.voter_id in votes_db:
        raise HTTPException(
            status_code=409,
            detail=f"Voter with id: {vote.voter_id} has already voted"
        )
    
    # Record the vote
    votes_db[vote.voter_id] = vote.candidate_id
    
    # Update candidate vote count
    candidates_db[vote.candidate_id]["votes"] += 1
    
    # Update voter status
    voters_db[vote.voter_id]["has_voted"] = True
    
    # Add to timeline with timestamp
    timestamp = datetime.now()
    vote_entry = {
        "vote_id": len(vote_timeline) + 1,
        "voter_id": vote.voter_id,
        "candidate_id": vote.candidate_id,
        "candidate_name": candidates_db[vote.candidate_id]["name"],
        "timestamp": timestamp.isoformat(),
        "vote_order": len(vote_timeline) + 1
    }
    vote_timeline.append(vote_entry)
    
    candidate_name = candidates_db[vote.candidate_id]["name"]
    
    return {
        "message": "Vote cast successfully",
        "voter_id": vote.voter_id,
        "candidate_id": str(vote.candidate_id),
        "candidate_name": candidate_name
    }

@app.get("/api/results", response_model=ElectionResults)
async def get_election_results():
    """Get current election results"""
    
    # Sort candidates by vote count (descending)
    sorted_candidates = sorted(
        candidates_db.values(),
        key=lambda x: x["votes"],
        reverse=True
    )
    
    total_votes = len(votes_db)
    
    return {
        "total_votes": total_votes,
        "results": sorted_candidates
    }

@app.get("/api/results/leaderboard", response_model=LeaderboardResponse)
async def get_leaderboard():
    """Get complete voting results leaderboard with rankings and percentages"""
    
    # Get all candidates sorted by votes (descending)
    sorted_candidates = sorted(
        candidates_db.values(),
        key=lambda x: x["votes"],
        reverse=True
    )
    
    total_votes = len(votes_db)
    total_candidates = len(candidates_db)
    
    # Create leaderboard with rankings and percentages
    leaderboard = []
    current_rank = 1
    previous_votes = None
    
    for i, candidate in enumerate(sorted_candidates):
        votes = candidate["votes"]
        
        # Handle ties - same votes get same rank
        if previous_votes is not None and votes != previous_votes:
            current_rank = i + 1
        
        # Calculate vote percentage
        vote_percentage = (votes / total_votes * 100) if total_votes > 0 else 0.0
        
        leaderboard_entry = {
            "rank": current_rank,
            "candidate_id": candidate["candidate_id"],
            "name": candidate["name"],
            "party": candidate["party"],
            "votes": votes,
            "vote_percentage": round(vote_percentage, 2)
        }
        
        leaderboard.append(leaderboard_entry)
        previous_votes = votes
    
    return {
        "total_votes": total_votes,
        "total_candidates": total_candidates,
        "leaderboard": leaderboard
    }

@app.get("/api/results/winner", response_model=WinnerResponse)
async def get_winner():
    """Get the winning candidate(s) - handles ties by returning all winners"""
    
    if not candidates_db:
        raise HTTPException(
            status_code=404,
            detail="No candidates registered"
        )
    
    # Find the maximum vote count
    max_votes = max(candidate["votes"] for candidate in candidates_db.values())
    
    # Get all candidates with the maximum votes (handles ties)
    winners = [
        candidate for candidate in candidates_db.values()
        if candidate["votes"] == max_votes
    ]
    
    # Determine if there's a tie
    is_tie = len(winners) > 1
    
    # Create appropriate message
    if is_tie:
        winner_names = [winner["name"] for winner in winners]
        message = f"Tie between {len(winners)} candidates: {', '.join(winner_names)} with {max_votes} votes each"
    else:
        winner = winners[0]
        if max_votes == 0:
            message = f"No votes cast yet. {winner['name']} is leading by default"
        else:
            message = f"{winner['name']} wins with {max_votes} votes"
    
    return {
        "is_tie": is_tie,
        "max_votes": max_votes,
        "winners": winners,
        "message": message
    }

@app.get("/api/votes/timeline", response_model=List[VoteTimelineEntry])
async def get_all_votes_timeline():
    """Get chronological timeline of all votes cast"""
    return vote_timeline

@app.get("/api/votes/timeline/{candidate_id}", response_model=TimelineResponse)
async def get_candidate_vote_timeline(candidate_id: int):
    """Get vote timeline for a specific candidate"""
    
    # Check if candidate exists
    if candidate_id not in candidates_db:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with id: {candidate_id} not found"
        )
    
    # Filter timeline for this candidate
    candidate_votes = [
        vote for vote in vote_timeline 
        if vote["candidate_id"] == candidate_id
    ]
    
    candidate = candidates_db[candidate_id]
    
    return {
        "candidate_id": candidate_id,
        "candidate_name": candidate["name"],
        "total_votes": len(candidate_votes),
        "timeline": candidate_votes
    }

@app.post("/api/votes/weighted", response_model=WeightedVoteResponse, status_code=201)
async def cast_weighted_vote(vote: WeightedVoteCreate):
    """Cast a weighted vote based on voter profile status"""
    
    # Check if voter exists
    if vote.voter_id not in voters_db:
        raise HTTPException(
            status_code=404,
            detail=f"Voter with id: {vote.voter_id} not found"
        )
    
    # Check if candidate exists
    if vote.candidate_id not in candidates_db:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with id: {vote.candidate_id} not found"
        )
    
    # Check if voter has already voted (any type of vote)
    if vote.voter_id in votes_db:
        raise HTTPException(
            status_code=409,
            detail=f"Voter with id: {vote.voter_id} has already voted"
        )
    
    voter = voters_db[vote.voter_id]
    
    # Calculate vote weight based on profile status
    if voter.get("profile_updated", False):
        vote_weight = 1.5  # 50% bonus for updated profiles
        profile_status = "Profile updated - 1.5x weight"
    else:
        vote_weight = 1.0  # Standard weight
        profile_status = "Standard profile - 1.0x weight"
    
    # Record the vote
    votes_db[vote.voter_id] = vote.candidate_id
    
    # Update candidate vote count with weight
    candidates_db[vote.candidate_id]["votes"] += vote_weight
    
    # Update voter status
    voters_db[vote.voter_id]["has_voted"] = True
    
    # Add to timeline with weight information
    timestamp = datetime.now()
    vote_entry = {
        "vote_id": len(vote_timeline) + 1,
        "voter_id": vote.voter_id,
        "candidate_id": vote.candidate_id,
        "candidate_name": candidates_db[vote.candidate_id]["name"],
        "timestamp": timestamp.isoformat(),
        "vote_order": len(vote_timeline) + 1,
        "vote_weight": vote_weight,
        "profile_status": profile_status
    }
    vote_timeline.append(vote_entry)
    
    candidate_name = candidates_db[vote.candidate_id]["name"]
    
    return {
        "message": f"Weighted vote cast successfully with {vote_weight}x weight",
        "voter_id": vote.voter_id,
        "candidate_id": str(vote.candidate_id),
        "candidate_name": candidate_name,
        "vote_weight": vote_weight,
        "profile_status": profile_status
    }

@app.get("/api/votes/range", response_model=RangeVoteQuery)
async def get_votes_in_range(
    candidate_id: int = Query(..., description="Candidate ID to filter votes for"),
    from_time: Optional[str] = Query(None, description="Start time (ISO format: 2025-09-15T10:00:00)"),
    to_time: Optional[str] = Query(None, description="End time (ISO format: 2025-09-15T20:00:00)")
):
    """Get votes for a candidate within a specific time range"""
    
    # Check if candidate exists
    if candidate_id not in candidates_db:
        raise HTTPException(
            status_code=404,
            detail=f"Candidate with id: {candidate_id} not found"
        )
    
    # Parse datetime strings
    try:
        start_time = None
        end_time = None
        
        if from_time:
            start_time = datetime.fromisoformat(from_time.replace('Z', '+00:00'))
        if to_time:
            end_time = datetime.fromisoformat(to_time.replace('Z', '+00:00'))
            
        # Validate date range
        if start_time and end_time and start_time >= end_time:
            raise HTTPException(
                status_code=400,
                detail="Start time must be before end time"
            )
            
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid date format. Use ISO format (e.g., 2025-09-15T10:00:00): {str(e)}"
        )
    
    # Filter votes for this candidate
    candidate_votes = [
        vote for vote in vote_timeline 
        if vote["candidate_id"] == candidate_id
    ]
    
    # Apply time range filtering
    filtered_votes = []
    for vote in candidate_votes:
        vote_time = datetime.fromisoformat(vote["timestamp"].replace('Z', '+00:00'))
        
        # Check if vote falls within range
        if start_time and vote_time < start_time:
            continue
        if end_time and vote_time > end_time:
            continue
            
        filtered_votes.append(vote)
    
    # Create date range description
    if from_time and to_time:
        date_range = f"From {from_time} to {to_time}"
    elif from_time:
        date_range = f"From {from_time} onwards"
    elif to_time:
        date_range = f"Up to {to_time}"
    else:
        date_range = "All time"
    
    candidate = candidates_db[candidate_id]
    
    return {
        "candidate_id": candidate_id,
        "candidate_name": candidate["name"],
        "total_votes_in_range": len(filtered_votes),
        "date_range": date_range,
        "votes": filtered_votes
    }

@app.get("/api/votes/range/all")
async def get_all_votes_in_range(
    from_time: Optional[str] = Query(None, description="Start time (ISO format)"),
    to_time: Optional[str] = Query(None, description="End time (ISO format)")
):
    """Get all votes (for all candidates) within a specific time range"""
    
    # Parse datetime strings
    try:
        start_time = None
        end_time = None
        
        if from_time:
            start_time = datetime.fromisoformat(from_time.replace('Z', '+00:00'))
        if to_time:
            end_time = datetime.fromisoformat(to_time.replace('Z', '+00:00'))
            
        # Validate date range
        if start_time and end_time and start_time >= end_time:
            raise HTTPException(
                status_code=400,
                detail="Start time must be before end time"
            )
            
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid date format. Use ISO format (e.g., 2025-09-15T10:00:00): {str(e)}"
        )
    
    # Apply time range filtering to all votes
    filtered_votes = []
    for vote in vote_timeline:
        vote_time = datetime.fromisoformat(vote["timestamp"].replace('Z', '+00:00'))
        
        # Check if vote falls within range
        if start_time and vote_time < start_time:
            continue
        if end_time and vote_time > end_time:
            continue
            
        filtered_votes.append(vote)
    
    # Create date range description
    if from_time and to_time:
        date_range = f"From {from_time} to {to_time}"
    elif from_time:
        date_range = f"From {from_time} onwards"
    elif to_time:
        date_range = f"Up to {to_time}"
    else:
        date_range = "All time"
    
    return {
        "total_votes_in_range": len(filtered_votes),
        "date_range": date_range,
        "votes": filtered_votes
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
