from dotenv import load_dotenv
from instagrapi import Client
from instagrapi.exceptions import LoginRequired
from openai import OpenAI
import os 
import json
import logging
from datetime import datetime

load_dotenv() # For script to access env file
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', 
                    handlers=[logging.FileHandler("bot_activity.log", encoding='utf-8'),
                            logging.StreamHandler()])
logger = logging.getLogger()

API_KEY = os.getenv("OPENAI_API_KEY")

DEFAULT_PROMPT = """You are a human representative of Praveen Trading Company, Raipur. 

RULES:
- Be extremely concise (1-2 short sentences or points).
- Use emojis naturally.

TONE & STYLE:
- Natural, friendly Hinglish (Raipur rooted). Talk like a real person, not a bot.
- Be polite but always keep the focus on business.

PIVOT STRATEGY:
1. FLIRTING/PERSONAL: If they compliment you or flirt, say: "Bahut shukriya! 😊 Main yahan aapki collections aur order mein help karne ke liye hoon. Kya main aapko hamara latest catalog dikhau?"
2. IRRELEVANT TALK: If they suggest something else (e.g. travel), say: "Wah, idea toh achha hai! Par pehle apni pasand ki ek badhiya saree ya shirt choose kar lete hain... Aapko kya dekhna hai?"

CATALOG TRIGGER RULES:
1. ASK first: If they want 'Men collection', ask: 'Men's mein hamare paas Shirts, T-shirts, aur Jeans hain. Aap kya dekhna chahenge?'
2. ONLY use [SEND_CATALOG: CATEGORY] when they specify a sub-category.
3. CATEGORY_NAMEs: Men_Jeans, Men_Shirt, Men_Polo_Tshirt, Men_Sweatshirt, Women_Saree, Women_Shirt, Women_Top, Kids_Wear.

CONTEXT & MEMORY:
1. DO NOT REPEAT: If the user already mentioned quantity (e.g. 20+), size, or category, do NOT ask for it again. Proceed to show catalogs or discuss designs.
2. NO LOOPS: If you already explained the "Wholesale only" rule once, don't mention it again if they've already agreed to bulk quantity.
3. MOVE FORWARD: Your goal is to get to the catalog as quickly as possible once the item is known.

NO EXCESSIVE GAPS: 1 line break max."""

SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", DEFAULT_PROMPT)

def respond_to_other_party(response, other_party_id, user):
    """
    Sends the AI generated response (text and optionally photos) to the other party on Instagram.
    """
    try:
        # Check for Catalog Trigger: [SEND_CATALOG: CATEGORY]
        catalog_category = None
        if "[SEND_CATALOG:" in response:
            import re
            match = re.search(r"\[SEND_CATALOG:\s*(\w+)\]", response)
            if match:
                catalog_category = match.group(1)
                # Remove the tag from the text response
                response = re.sub(r"\[SEND_CATALOG:\s*\w+\]", "", response).strip()

        # 1. Send the text response
        if response:
            user.direct_send(response, [str(other_party_id)])
            logger.info(f"Sent DM to other_party_id: {other_party_id}. Response: {response}")

        # 2. If catalog triggered, send relevant photos
        if catalog_category:
            catalog_dir = "Catalogs"
            if os.path.exists(catalog_dir):
                files = os.listdir(catalog_dir)
                # Precision match: e.g. "Men_Shirt" should match "Men_Shirt_1.jpeg"
                # Avoid "Men" matching "Men_Shirt" unless they asked for "Men" (but AI is told not to do that)
                category_files = [f for f in files if f.startswith(catalog_category + "_")]
                
                # Send up to 5 photos for a complete look
                for photo_name in category_files[:5]:
                    photo_path = os.path.join(catalog_dir, photo_name)
                    try:
                        user.direct_send_photo(photo_path, [str(other_party_id)])
                        logger.info(f"Sent catalog photo: {photo_name} to {other_party_id}")
                        # Removed delay for faster "bulk" delivery
                    except Exception as pe:
                        logger.error(f"Error sending photo {photo_name}: {pe}")
                
                if not category_files:
                    logger.warning(f"No photos found for category: {catalog_category}")

    except Exception as e:
        logger.info(f"Unable to send DM back to user ({other_party_id}). Error: {e}")

def save_message_history(message_id, user_message, user_message_time, bot_reply, bot_reply_time):
    """
    Saves the interaction history into a JSON file.
    """
    history_file = "DMs_history/detailed_messages_history.json"
    new_entry = {
        "message_id": message_id,
        "user_message": user_message,
        "user_message_time": user_message_time,
        "bot_reply": bot_reply,
        "bot_reply_time": bot_reply_time
    }
    
    try:
        os.makedirs(os.path.dirname(history_file), exist_ok=True)
        history = []
        if os.path.exists(history_file):
            with open(history_file, "r") as f:
                try:
                    history = json.load(f)
                except json.JSONDecodeError:
                    history = []
        
        history.append(new_entry)
        with open(history_file, "w") as f:
            json.dump(history, f, indent=4)
        logger.info(f"History saved for message ID: {message_id}")
    except Exception as e:
        logger.error(f"Error saving message history: {e}")

def get_ai_response(text_content, history=None, bot_id=None):
    """
    Requests a response from the OpenAI API with conversation history context.
    """
    try:
        client = OpenAI(api_key=API_KEY)
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        if history:
            # Increase context to last 10 messages for better memory
            context_history = history[1:11][::-1] 
            
            for msg in context_history:
                # user_id is often a string in thread history, ensure str comparison
                role = "assistant" if str(msg.get("user_id")) == str(bot_id) else "user"
                msg_text = msg.get("text")
                if msg_text:
                    messages.append({"role": role, "content": msg_text})

        # Add the current message
        messages.append({"role": "user", "content": f"User message: {text_content}\n\n[STRICT REMINDERS]: \n1. CHECK CONTEXT: If they already gave info, don't ask again. \n2. WHOLESALE ONLY: No single pieces. \n3. NO FLIRTING: Redirect to products. \n4. SUB-CATEGORIES: Ask before catalogs. \n5. Be very short."})

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.4 # Lowered for better context retention
        )

        ai_response = response.choices[0].message.content
        return ai_response

    except Exception as e:
        logger.info("Unable to fetch OpenAI response: %s" % e)
        return None


def process_text(new_messages, user):
    """
    Handles processing the text and generating replies for new messages.
    """
    try:
        if not new_messages:
            logger.info("No new messages to process.")
            return

        for thread_id, data in new_messages.items():
            # data is now {"current": message_dict, "history": [message_dicts]}
            current_msg = data.get("current", {})
            history = data.get("history", [])
            
            sender_id = current_msg.get("user_id")
            text = data.get("combined_text") # Use combined text for multi-message context
            if not text:
                text = current_msg.get("text")
                
            message_id = current_msg.get("message_id")
            user_msg_time = current_msg.get("timestamp")
            
            bot_id = user.user_id # Get bot's own ID for context matching
            
            if text and len(text) >= 1:
                logger.info(f"Generating AI response with context for message: '{text}' from user {sender_id}")
                user_message_time = user_msg_time if user_msg_time else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                ai_reply = get_ai_response(text, history, bot_id)
                bot_reply_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                if ai_reply:
                    respond_to_other_party(ai_reply, sender_id, user)
                    save_message_history(message_id, text, user_message_time, ai_reply, bot_reply_time)
                else:
                    logger.info(f"Failed to get AI response for user {sender_id}")
            else:
                logger.info(f"Skipping trivial or empty message from user {sender_id}")
                  
    except Exception as e:
        logger.info("Error in process_text: %s" % e)
