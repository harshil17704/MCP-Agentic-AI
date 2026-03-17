from google import genai
client = genai.Client(api_key="AIzaSyDrCnbq2FUpdwHWZ-fNTelgDSo4znsXE1c")

for chunk in client.models.generate_content_stream(
    model="gemini-2.5-flash",
    contents="Say hello in 3 words"
):
    print(chunk.text, end="")
