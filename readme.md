# 🤖 Insta Agent (Praveen Trading Company) - Setup Guide

This guide will help you set up and run the Instagram automation bot for **Praveen Trading Company**, Raipur.

---

## 📋 Table of Contents
1. [Requirements](#1-requirements)
2. [Step 1: Installation](#step-1-installation)
3. [Step 2: Configuration (.env Setup)](#step-2-configuration-env-setup)
4. [Step 3: Running the Bot](#step-4-running-the-bot)
5. [Troubleshooting](#troubleshooting-common-errors)

---

## ✨ Features (Praveen Trading Edition)

1.  **Wholesale Persona**: The bot acts as a human representative of Praveen Trading Company, specializing in School Uniforms, Sarees, and Readymade Garments.
2.  **Lead Generation**: Automatically asks for WhatsApp numbers for catalogs and encourages shop visits to Pandri, Raipur.
3.  **Hinglish Support**: Optimized for local Raipur customers using natural Hinglish.
4.  **Emoji Support**: Fixed logging issues to support emojis in all activity logs.

---

## 1. Requirements
*   **Python 3.8+**
*   **Instagram Account**
*   **OpenAI API Key**

---

## Step 2: Configuration (.env Setup)

Fill in the details in the `.env` file:

```env
IG_USERNAME="your_instagram_username"
IG_PASSWORD="your_instagram_password"
OPENAI_API_KEY="sk-proj-xxxx"
SYSTEM_PROMPT="You are a representative of Praveen Trading Company..."
```

---

## 🛠 Project Structure

*   `automate_page.py`: Main execution file.
*   `message_handler.py`: Logic for reading Instagram DMs.
*   `deepseek_api.py`: Logic for OpenAI responses (Praveen Trading Persona).
*   `posting.py`: Logic for Instagram posts/stories.
*   `DMs_history/`: Chat history storage.

---

## ⚠️ Troubleshooting

| Error | Solution |
| :--- | :--- |
| **BadPassword** | Check .env credentials. |
| **ChallengeRequired** | Open Instagram app and click "It was me". |
| **IP Blacklisted** | Use mobile hotspot. |

---

**Made with ❤️ for Praveen Trading Company.**
