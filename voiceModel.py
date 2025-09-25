import openai
import speech_recognition as sr
import os
import pyttsx3

engine = pyttsx3.init()

# RATE
def voice(audio):
    rate = engine.getProperty('rate')   # getting details of current speaking rat                     # printing current voice rate
    engine.setProperty('rate', 200)     # setting up new voice rate

    # VOLUME
    volume = engine.getProperty('volume')   # getting to know current volume level (min=0 and max=1)
    print(volume)                          # printing current volume level
    engine.setProperty('volume',1)    # setting up volume level  between 0 and 1

    # VOICE
    voices = engine.getProperty('voices')       # getting details of current voice
    engine.setProperty('voice', voices[0].id)  # changing index, changes voices. 1 for female

    engine.say(audio)
    
    engine.runAndWait()
    engine.stop()


def openAI(promt):

    # Make a request
    response = openai.Completion.create(
        engine="text-davinci-002",  # specify the engine
        prompt=promt,
        max_tokens=100
    )

    # Access the generated text
    generated_text = response['choices'][0]['text']
    print(generated_text)






try:

    print("Listening...")
    with sr.Microphone() as source:
        if source:
            audio = recognizer.listen(source)

        promt = recognizer.recognize_google(audio)

        promt = promt.upper()
        voice(promt)
        print(promt)
except sr.UnknownValueError as e:
    print(e)




