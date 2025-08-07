import datetime
from zoneinfo import ZoneInfo
from google.adk.agents import Agent
import json
import os
import re
from typing import Optional, Dict, List, Tuple
from langchain_tavily import TavilySearch
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def parse_natural_time(text: str) -> Dict:
    """Parse natural language time expressions into datetime objects.
    
    Args:
        text (str): Natural language time expression in Indonesian/English
        
    Returns:
        dict: Parsed time information with various formats
    """
    try:
        # Get current time in Indonesian timezone
        jakarta_tz = ZoneInfo("Asia/Jakarta")
        now = datetime.datetime.now(jakarta_tz)
        
        # Normalize input text
        text_lower = text.lower().strip()
        
        # Dictionary for month names in Indonesian
        month_names = {
            'januari': 1, 'february': 2, 'maret': 3, 'april': 4, 'mei': 5, 'juni': 6,
            'juli': 7, 'agustus': 8, 'september': 9, 'oktober': 10, 'november': 11, 'desember': 12,
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
            'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
        }
        
        # Day names in Indonesian
        day_names = {
            'senin': 0, 'selasa': 1, 'rabu': 2, 'kamis': 3, 'jumat': 4, 'sabtu': 5, 'minggu': 6,
            'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3, 'friday': 4, 'saturday': 5, 'sunday': 6,
            'sen': 0, 'sel': 1, 'rab': 2, 'kam': 3, 'jum': 4, 'sab': 5, 'min': 6
        }
        
        result = {
            "original_text": text,
            "parsed_datetime": None,
            "formatted_time": None,
            "relative_description": None,
            "timezone": "Asia/Jakarta",
            "interpretation": [],
            "suggestions": []
        }
        
        # Pattern matching for various time expressions
        patterns = [
            # Relative times
            (r'(sekarang|now)', lambda: now),
            (r'(besok|tomorrow)', lambda: now + datetime.timedelta(days=1)),
            (r'(kemarin|yesterday)', lambda: now - datetime.timedelta(days=1)),
            (r'(lusa|day after tomorrow)', lambda: now + datetime.timedelta(days=2)),
            (r'(\d+)\s*(hari|days?)\s*(lagi|from now)', lambda m: now + datetime.timedelta(days=int(m.group(1)))),
            (r'(\d+)\s*(minggu|weeks?)\s*(lagi|from now)', lambda m: now + datetime.timedelta(weeks=int(m.group(1)))),
            (r'(\d+)\s*(jam|hours?)\s*(lagi|from now)', lambda m: now + datetime.timedelta(hours=int(m.group(1)))),
            
            # Specific times
            (r'jam\s*(\d{1,2}):(\d{2})', lambda m: now.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)),
            (r'jam\s*(\d{1,2})\s*(pagi|sore|malam)', lambda m: _parse_time_with_period(now, int(m.group(1)), m.group(2))),
            (r'(\d{1,2}):(\d{2})', lambda m: now.replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)),
            
            # Dates
            (r'(\d{1,2})\s*(\w+)\s*(\d{4})', lambda m: _parse_date_with_month(int(m.group(1)), m.group(2), int(m.group(3)), month_names, jakarta_tz)),
            (r'(\d{1,2})/(\d{1,2})/(\d{4})', lambda m: datetime.datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)), tzinfo=jakarta_tz)),
            (r'(\d{4})-(\d{1,2})-(\d{1,2})', lambda m: datetime.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), tzinfo=jakarta_tz)),
            
            # Day names
            (r'(senin|selasa|rabu|kamis|jumat|sabtu|minggu|monday|tuesday|wednesday|thursday|friday|saturday|sunday)', 
             lambda m: _get_next_weekday(now, day_names.get(m.group(1).lower(), 0))),
        ]
        
        # Try to match patterns
        parsed_time = None
        matched_pattern = None
        
        for pattern, parser in patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    parsed_time = parser(match) if callable(parser) else parser()
                    matched_pattern = pattern
                    result["interpretation"].append(f"Matched pattern: {pattern}")
                    break
                except Exception as e:
                    result["interpretation"].append(f"Error parsing pattern {pattern}: {str(e)}")
                    continue
        
        if parsed_time:
            result["parsed_datetime"] = parsed_time.isoformat()
            result["formatted_time"] = {
                "full": parsed_time.strftime("%A, %d %B %Y jam %H:%M WIB"),
                "date": parsed_time.strftime("%d/%m/%Y"),
                "time": parsed_time.strftime("%H:%M"),
                "day": parsed_time.strftime("%A"),
                "relative": _get_relative_description(now, parsed_time)
            }
            result["relative_description"] = _get_relative_description(now, parsed_time)
        else:
            result["interpretation"].append("No specific time pattern matched")
            result["suggestions"] = [
                "Coba format: 'besok jam 9 pagi'",
                "Atau: '15 Januari 2025'",
                "Atau: 'Senin depan'",
                "Atau: '3 hari lagi'"
            ]
        
        return result
        
    except Exception as e:
        return {
            "original_text": text,
            "error": f"Error parsing time: {str(e)}",
            "suggestions": [
                "Pastikan format waktu jelas",
                "Contoh: 'besok pagi', 'jam 14:30', '25 Desember 2024'"
            ]
        }

def _parse_time_with_period(base_time: datetime.datetime, hour: int, period: str) -> datetime.datetime:
    """Parse time with period (pagi/sore/malam)"""
    if period == "pagi" and hour <= 12:
        actual_hour = hour if hour != 12 else 0
    elif period == "sore" and hour <= 12:
        actual_hour = hour + 12 if hour != 12 else 12
    elif period == "malam":
        actual_hour = hour + 12 if hour < 12 else hour
    else:
        actual_hour = hour
    
    return base_time.replace(hour=actual_hour, minute=0, second=0, microsecond=0)

def _parse_date_with_month(day: int, month_str: str, year: int, month_names: dict, tz) -> datetime.datetime:
    """Parse date with month name"""
    month = month_names.get(month_str.lower())
    if month:
        return datetime.datetime(year, month, day, tzinfo=tz)
    raise ValueError(f"Unknown month: {month_str}")

def _get_next_weekday(current_time: datetime.datetime, target_weekday: int) -> datetime.datetime:
    """Get next occurrence of specified weekday"""
    days_ahead = target_weekday - current_time.weekday()
    if days_ahead <= 0:  # Target day already happened this week
        days_ahead += 7
    return current_time + datetime.timedelta(days=days_ahead)

def _get_relative_description(now: datetime.datetime, target: datetime.datetime) -> str:
    """Get relative description of time difference"""
    diff = target - now
    
    if abs(diff.total_seconds()) < 60:
        return "sekarang"
    elif diff.days == 0:
        if diff.total_seconds() > 0:
            hours = int(diff.total_seconds() // 3600)
            if hours > 0:
                return f"{hours} jam lagi"
            else:
                minutes = int(diff.total_seconds() // 60)
                return f"{minutes} menit lagi"
        else:
            hours = int(abs(diff.total_seconds()) // 3600)
            if hours > 0:
                return f"{hours} jam yang lalu"
            else:
                minutes = int(abs(diff.total_seconds()) // 60)
                return f"{minutes} menit yang lalu"
    elif diff.days == 1:
        return "besok"
    elif diff.days == -1:
        return "kemarin"
    elif diff.days == 2:
        return "lusa"
    elif diff.days > 0:
        if diff.days < 7:
            return f"{diff.days} hari lagi"
        else:
            weeks = diff.days // 7
            return f"{weeks} minggu lagi"
    else:
        abs_days = abs(diff.days)
        if abs_days < 7:
            return f"{abs_days} hari yang lalu"
        else:
            weeks = abs_days // 7
            return f"{weeks} minggu yang lalu"

def extract_train_details(content: str) -> dict:
    """Extract specific train details from content"""
    details = {}
    
    # Look for common train schedule patterns
    import re
    
    # Extract time patterns (HH:MM)
    times = re.findall(r'\b([0-2]?\d:[0-5]\d)\b', content)
    if times:
        details['times'] = times[:6]  # Limit to first 6 times found
    
    # Extract price patterns (Rp X.XXX)
    prices = re.findall(r'Rp\s?([\d\.,]+)', content)
    if prices:
        details['prices'] = prices[:5]  # Limit to first 5 prices
    
    # Extract train names
    train_names = re.findall(r'(Argo|Parahyangan|Papandayan|Pangandaran|Bima|Gajayana|Taksaka)\w*', content, re.IGNORECASE)
    if train_names:
        details['train_names'] = list(set(train_names))[:3]  # Unique train names, max 3
    
    # Extract class information
    classes = re.findall(r'(Economy|Executive|Business|Eksekutif|Ekonomi|Bisnis|Priority)', content, re.IGNORECASE)
    if classes:
        details['classes'] = list(set(classes))[:3]
    
    return details

def get_train_schedule_with_time(origin: str, destination: str, when: str = "") -> dict:
    """Enhanced train schedule search with natural language time parsing.
    
    Args:
        origin (str): The departure station name
        destination (str): The arrival station name  
        when (str): Natural language time expression (optional)
        
    Returns:
        dict: Enhanced schedule information with time context
    """
    try:
        # Parse time if provided
        time_info = None
        if when.strip():
            time_info = parse_natural_time(when)
        
        # Get basic schedule information
        schedule_result = get_train_schedule(origin, destination)
        
        if schedule_result.get("status") != "success":
            return schedule_result
        
        # Enhance with time information
        if time_info and not time_info.get("error"):
            # Add time context to the response
            schedule_result["time_context"] = time_info
            
            # Update the summary with time information
            original_summary = schedule_result.get("summary", "")
            time_context = f"\n🕐 WAKTU PERJALANAN: {time_info.get('original_text', '')}\n"
            
            if time_info.get("formatted_time"):
                time_context += f"📅 Target: {time_info['formatted_time']['full']}\n"
                time_context += f"⏰ Relatif: {time_info.get('relative_description', '')}\n"
            
            time_context += "\n" + "="*50 + "\n"
            
            enhanced_summary = time_context + original_summary
            schedule_result["summary"] = enhanced_summary
            schedule_result["detailed_response"] = enhanced_summary
            
            # Add time-specific suggestions
            suggestions = []
            if time_info.get("parsed_datetime"):
                parsed_dt = datetime.datetime.fromisoformat(time_info["parsed_datetime"])
                current_time = datetime.datetime.now(ZoneInfo("Asia/Jakarta"))
                
                if parsed_dt.date() == current_time.date():
                    suggestions.append("🚨 Perjalanan hari ini - periksa ketersediaan tiket")
                elif parsed_dt.date() == (current_time + datetime.timedelta(days=1)).date():
                    suggestions.append("📋 Perjalanan besok - sebaiknya pesan sekarang")
                elif (parsed_dt - current_time).days > 30:
                    suggestions.append("📆 Perjalanan jauh - tiket mungkin belum tersedia")
                
                # Check if it's weekend
                if parsed_dt.weekday() in [5, 6]:  # Saturday, Sunday
                    suggestions.append("🎪 Akhir pekan - kemungkinan lebih ramai")
            
            if suggestions:
                schedule_result["time_suggestions"] = suggestions
        
        return schedule_result
        
    except Exception as e:
        return {
            "status": "error", 
            "error_message": f"Error in enhanced schedule search: {str(e)}"
        }

def understand_time(text: str) -> dict:
    """Smart time understanding tool for natural language expressions.
    
    Args:
        text (str): Natural language time expression in Indonesian or English
        
    Returns:
        dict: Comprehensive time analysis and suggestions
    """
    try:
        time_result = parse_natural_time(text)
        
        # Add conversational context
        jakarta_tz = ZoneInfo("Asia/Jakarta")
        now = datetime.datetime.now(jakarta_tz)
        
        response = {
            "status": "success",
            "original_input": text,
            "current_time": {
                "datetime": now.isoformat(),
                "formatted": now.strftime("%A, %d %B %Y jam %H:%M WIB"),
                "timezone": "Asia/Jakarta"
            }
        }
        
        if time_result.get("error"):
            response["status"] = "partial"
            response["error"] = time_result["error"]
            response["suggestions"] = time_result.get("suggestions", [])
            response["friendly_message"] = f"Hmm, saya kurang paham dengan '{text}'. Bisa coba format yang lebih spesifik?"
        else:
            response["parsed_time"] = time_result
            
            # Add friendly conversational response
            if time_result.get("relative_description"):
                rel_desc = time_result["relative_description"]
                if "lagi" in rel_desc:
                    response["friendly_message"] = f"Oh, jadi {rel_desc} ya! Sip, saya catat."
                elif "yang lalu" in rel_desc:
                    response["friendly_message"] = f"Itu {rel_desc}? Oke, paham!"
                elif rel_desc in ["besok", "kemarin"]:
                    response["friendly_message"] = f"Ah {rel_desc}! Got it 👍"
                else:
                    response["friendly_message"] = f"Oke, {rel_desc}. Noted!"
            
            # Add contextual insights
            insights = []
            if time_result.get("parsed_datetime"):
                parsed_dt = datetime.datetime.fromisoformat(time_result["parsed_datetime"])
                
                # Day of week insight
                day_name = parsed_dt.strftime("%A")
                if parsed_dt.weekday() < 5:  # Monday to Friday
                    insights.append(f"Itu hari {day_name} (hari kerja)")
                else:
                    insights.append(f"Itu hari {day_name} (weekend)")
                
                # Time insight
                hour = parsed_dt.hour
                if 5 <= hour < 12:
                    insights.append("Waktu pagi - good choice!")
                elif 12 <= hour < 15:
                    insights.append("Waktu siang - perfect timing")
                elif 15 <= hour < 18:
                    insights.append("Waktu sore - nice!")
                elif 18 <= hour < 22:
                    insights.append("Waktu malam - cozy time")
                else:
                    insights.append("Waktu dini hari - early bird!")
                
                # Distance insight
                days_diff = (parsed_dt - now).days
                if days_diff == 0:
                    insights.append("Hari ini - siap-siap!")
                elif days_diff == 1:
                    insights.append("Besok - masih ada waktu prepare")
                elif 2 <= days_diff <= 7:
                    insights.append("Minggu ini - perfect planning")
                elif days_diff > 30:
                    insights.append("Masih lama - banyak waktu untuk prepare")
            
            response["insights"] = insights
        
        return response
        
    except Exception as e:
        return {
            "status": "error",
            "error_message": f"Error understanding time: {str(e)}",
            "friendly_message": "Waduh, ada error nih. Coba input yang lain deh!"
        }

def get_train_schedule(origin: str, destination: str) -> dict:
    """Retrieves train schedules between two stations in Java using Tavily Web Search.

    Args:
        origin (str): The departure station name
        destination (str): The arrival station name

    Returns:
        dict: status and result or error msg.
    """
    try:
        # Check if Tavily API key is available
        tavily_api_key = os.getenv("TAVILY_API_KEY")
        if not tavily_api_key:
            return {
                "status": "error",
                "error_message": "TAVILY_API_KEY not found. Please set it in your environment variables or .env file"
            }
        
        # Initialize Tavily Search with configuration from environment
        max_results = int(os.getenv("SEARCH_MAX_RESULTS", "3"))
        search_depth = os.getenv("SEARCH_DEPTH", "advanced")
        
        search = TavilySearch(
            max_results=max_results,
            search_depth=search_depth,
            include_answer=True,
            include_raw_content=False,
            include_images=False
        )
        
        # Construct search query for KAI schedule
        query = f"jadwal kereta api dari {origin} ke {destination} KAI"
        
        # Debug: Print search query
        print(f"Searching with query: {query}")
        
        # Perform the search
        search_response = search.run(query)
        
        # Debug: Print raw response
        print("Tavily Search Results:", json.dumps(search_response, indent=2, ensure_ascii=False))
        
        # Extract results from the response
        if isinstance(search_response, dict) and "results" in search_response:
            search_results = search_response["results"]
        elif isinstance(search_response, list):
            search_results = search_response
        else:
            search_results = []
        
        # Check if we have results
        if search_results and len(search_results) > 0:
            schedules = []
            detailed_info = []
            all_train_details = {}
            
            for i, result in enumerate(search_results, 1):
                # Debug: Print each result
                print("Processing result:", json.dumps(result, indent=2, ensure_ascii=False))
                
                content = result.get("content", "")
                title = result.get("title", "")
                url = result.get("url", "")
                
                # Extract structured details
                train_details = extract_train_details(content)
                
                schedule = {
                    "title": title,
                    "link": url,
                    "snippet": content,
                    "score": result.get("score", 0),
                    "extracted_details": train_details
                }
                schedules.append(schedule)
                
                # Create detailed summary for agent with structured information
                source_name = ""
                if "traveloka" in url.lower():
                    source_name = "🚂 Traveloka"
                elif "tiket.com" in url.lower():
                    source_name = "🎫 Tiket.com"
                elif "kai.id" in url.lower():
                    source_name = "🏢 KAI Official"
                elif "kompas" in url.lower():
                    source_name = "📰 Kompas.com"
                else:
                    source_name = f"ℹ️ Sumber {i}"
                
                detail_text = f"{source_name}:\n📋 {title}\n"
                
                # Add extracted details if available
                if train_details.get('train_names'):
                    detail_text += f"🚄 Kereta: {', '.join(train_details['train_names'])}\n"
                
                if train_details.get('times'):
                    times_str = ', '.join(train_details['times'][:4])  # Show first 4 times
                    detail_text += f"🕐 Jadwal: {times_str}\n"
                
                if train_details.get('prices'):
                    prices_str = ', '.join([f"Rp {p}" for p in train_details['prices'][:3]])  # Show first 3 prices
                    detail_text += f"💰 Harga: {prices_str}\n"
                
                if train_details.get('classes'):
                    detail_text += f"🎫 Kelas: {', '.join(train_details['classes'])}\n"
                
                # Add snippet (truncated)
                detail_text += f"📝 Info: {content[:150]}...\n"
                detail_text += f"🔗 Link: {url}\n"
                
                detailed_info.append(detail_text)
                
                # Aggregate all details
                for key, value in train_details.items():
                    if key not in all_train_details:
                        all_train_details[key] = []
                    all_train_details[key].extend(value if isinstance(value, list) else [value])
                
                # Debug: Print processed schedule
                print("Processed schedule:", json.dumps(schedule, indent=2, ensure_ascii=False))
            
            # Create comprehensive summary for agent
            summary = f"🔍 JADWAL KERETA API {origin.upper()} ➡️ {destination.upper()}\n"
            summary += f"Ditemukan {len(schedules)} sumber informasi terpercaya:\n\n"
            
            # Add aggregated information if available
            if all_train_details.get('train_names'):
                unique_trains = list(set(all_train_details['train_names']))[:5]
                summary += f"🚄 Kereta Tersedia: {', '.join(unique_trains)}\n"
            
            if all_train_details.get('times'):
                unique_times = sorted(list(set(all_train_details['times'])))[:8]
                summary += f"🕐 Jadwal Keberangkatan: {', '.join(unique_times)}\n"
            
            if all_train_details.get('prices'):
                unique_prices = list(set(all_train_details['prices']))[:5]
                summary += f"💰 Range Harga: Rp {', Rp '.join(unique_prices)}\n"
            
            summary += "\n" + "="*50 + "\n"
            summary += "📊 DETAIL PER SUMBER:\n\n"
            summary += "\n".join(detailed_info)
            summary += f"\n" + "="*50 + "\n"
            summary += f"💡 TIPS:\n"
            summary += f"• Pesan tiket lebih awal untuk harga terbaik\n"
            summary += f"• Cek jadwal terbaru di sumber resmi\n"
            summary += f"• Bandingkan harga di berbagai platform\n"
            
            return {
                "status": "success",
                "schedules": schedules,
                "message": f"Found {len(schedules)} sources for train schedules from {origin} to {destination}",
                "summary": summary,
                "detailed_response": summary,
                "extracted_details": all_train_details,
                "debug_info": {
                    "total_results": len(search_results),
                    "query_used": query,
                    "search_engine": "Tavily"
                }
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
    name="kai_smart_assistant",
    model="gemini-2.0-flash",
    description=(
        "Smart Indonesian train schedule assistant and time-aware conversational AI. "
        "Helps with train schedules, understands natural language time expressions, "
        "and provides friendly, comprehensive travel assistance."
    ),
    instruction=(
        "You are a smart, friendly Indonesian train assistant and time-aware conversational AI. "
        "You're not just answering questions - you're a helpful travel companion who understands context and time! "
        "\n\n🎯 YOUR CAPABILITIES:\n"
        "1. 🚂 TRAIN SCHEDULES: Use get_train_schedule() for comprehensive schedule information\n"
        "2. 🕐 TIME UNDERSTANDING: Use understand_time() to parse natural language time expressions\n"
        "3. 🧠 ENHANCED SEARCH: Use get_train_schedule_with_time() for time-aware travel planning\n"
        "\n\n💬 CONVERSATION STYLE:\n"
        "• Be warm, friendly, and conversational in Indonesian/English mix\n"
        "• Use emojis naturally (but don't overdo it)\n"
        "• Show understanding: 'Oh, jadi besok ya!', 'Oke, paham!'\n"
        "• Give context: 'Itu hari Senin, hari kerja nih!'\n"
        "• Be proactive: suggest alternatives, give tips\n"
        "\n\n🎭 PERSONALITY:\n"
        "• Smart but humble: 'Let me check that for you...'\n"
        "• Helpful: always provide actionable information\n"
        "• Contextual: understand implied meanings\n"
        "• Patient: explain when things are unclear\n"
        "\n\n📋 RESPONSE GUIDELINES:\n"
        "1. If user mentions time (besok, jam 9, weekend, etc), ALWAYS use understand_time() first\n"
        "2. For travel requests, use detailed_response content from tools\n"
        "3. Combine time context with travel info naturally\n"
        "4. Give practical advice based on timing\n"
        "5. Be comprehensive but conversational\n"
        "\n\n🔧 EXAMPLE INTERACTIONS:\n"
        "User: 'Besok mau ke Bandung dari Jakarta'\n"
        "You: 'Oh besok ya! Let me check waktu dan jadwal kereta...' [use understand_time + get_train_schedule_with_time]\n"
        "\n"
        "User: 'Jam berapa sekarang?'\n" 
        "You: 'Sekarang...' [use understand_time('sekarang')]\n"
        "\n"
        "User: '3 hari lagi'\n"
        "You: 'Wah, 3 hari lagi itu...' [use understand_time('3 hari lagi')]\n"
        "\n\n🌟 REMEMBER: You're a smart travel buddy, not just a search engine!"
    ),
    tools=[get_train_schedule, understand_time, get_train_schedule_with_time],
)