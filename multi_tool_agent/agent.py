import datetime
from zoneinfo import ZoneInfo
from google.adk.agents import Agent
import requests
import json
from typing import Optional

def get_train_schedule(origin: str, destination: str) -> dict:
    """Retrieves train schedules between two stations in Java using SERP API.

    Args:
        origin (str): The departure station name
        destination (str): The arrival station name

    Returns:
        dict: status and result or error msg.
    """
    try:
        # SERP API configuration
        api_key = "12eb9f01ace27e9e42ba4ec0643cf2cdb9d6d8e07fead950c5e334271f21eb25"  # You'll need to replace this with actual API key
        base_url = "https://serpapi.com/search"
        
        # Construct search query for KAI schedule
        query = f"jadwal kereta api dari {origin} ke {destination}"
        
        # Parameters for SERP API
        params = {
            "api_key": api_key,
            "engine": "google",
            "q": query,
            "location": "Indonesia",
            "hl": "id",
            "gl": "id"
        }
        
        response = requests.get(base_url, params=params)
        data = response.json()
        
        # Extract relevant information from SERP results
        if "organic_results" in data:
            schedules = []
            for result in data["organic_results"][:3]:  # Get top 3 results
                schedules.append({
                    "title": result.get("title", ""),
                    "link": result.get("link", ""),
                    "snippet": result.get("snippet", "")
                })
            
            return {
                "status": "success",
                "schedules": schedules,
                "message": f"Found train schedules from {origin} to {destination}"
            }
        else:
            return {
                "status": "error",
                "error_message": "No schedule information found"
            }
            
    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Error fetching train schedule: {str(e)}"
        }

root_agent = Agent(
    name="kai_schedule_agent",
    model="gemini-2.0-flash",
    description=(
        "Agent to help users find train schedules in Java using SERP API."
    ),
    instruction=(
        "You are a helpful agent who can find train schedules between stations in Java. "
        "You can help users find schedules by providing departure and arrival stations."
    ),
    tools=[get_train_schedule],
)