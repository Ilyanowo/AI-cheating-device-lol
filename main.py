from groq import Groq
from PIL import Image
import pytesseract
import fitz
import pyttsx3
from dotenv import load_dotenv
import os 

load_dotenv()

def pdf_parser(file_path):
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        pix = page.get_pixmap()
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        text += pytesseract.image_to_string(img)
    return text

def speak(text):
    engine = pyttsx3.init()
    engine.setProperty("rate", 150)
    engine.setProperty("volume", 1.0)
    engine.say(text)
    engine.runAndWait()
    engine.stop() 

def main():
    api_key = os.getenv("GROQ_API_KEY")
    client = Groq(api_key=api_key)
    session_memory = f"This is a pdf I will use for an exam. Every single question I ask you will be a question from the exam. Make sure you answer these questions. Make it very very short. I only need the bare bones answers for this exam, but accurate and concise answers.\nPDF Text:\n {pdf_parser("PDFs/Week 9 -  Filipino Youth Today.pdf")} \n"
    
    while True:
        question = input("Ask a question ['q' to exit]: ")
        if question.lower() == "q":
            break

        prompt = session_memory + f"\nUser Question: {question}\nAnswer: "
        response = client.chat.completions.create(
            model = "llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=512
        )

        answer = response.choices[0].message.content

        print(answer)
        speak(answer)
        session_memory += f"\nUser Question: {question}\nAnswer: {response.choices[0].message.content}\n"



if __name__ == "__main__":
    main()