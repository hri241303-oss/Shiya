from google import genai
client = genai.Client()
audio_file = client.files.upload(file='audio.wav')
response = client.models.generate_content(
model='gemini-2.5-flash',
contents=[audio_file, 'what is said here? answer it'],
)
print(response.text)
