# Frank - Solo project
# Topic: Music Library Organiser and Playlist Builder

# Welcome, this is my project/program. My program deals with music organization and making new playlist. Inside this program you will find a "librairy" containing songs that can be found within my playlist and podcast that I made up :/ . I employed the use of an AI assistant to find tracks I ask for. Instruction and explanation will be listed below 
#↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓

## require downloads and software. Make you you don't have a potatoe to be able to run these

1. Install Python 3(latest addition of course)
2. Install Ollama (yes AI is scray but also useful)
2.1 make sure your ollama model is qwen 3:1.7b and is running(use a guide to check if ollama is running in your device, note IOS application may have a different guide).

# how do you run this master piece?

Open the folder called "Coding_Source" and type 

python main.py (should be where we will conduct our interface).

# program/project entails.

Coding_source/↓↓↓↓↓

main.py (The menu,where the fun stuff happens)
Media_source.py (classes of media, songs, and Podcast)
library.py (interaction with main and digital library. Load, save, and search for songs and/or podcast)
playlist.py(creation of playlist. )
algorithms.py(organization, I used quicksort)
exceptions.py (custom error, the error police headquarters)
llm_client.py(Speaker to Ollama, the mythical A.I, send question towards Ollama)
rag.py(works in combination with ollama to find tracka and build that matches the prompt)
ai_assistant.py(marriage couple for rag.py and llm_client.py)
Data_storage ----> Library.json (where all the songs and podcast can be found).

# How to use the AI Assistant

1.The python is build to match to whatever is asked or whichever question is asked by rag.py
2.Only those tracks are sent to the local mode.
3. If they find the track, they repeat the track info following the code, if not, it will give a not_in_source response.
4.5. If Ollama is off, the program prints a warning and a plain matching tracks instead, and the menu keep working.

library.json had raw seconds of music. To convert them into minutes and seconds, the method can be found in Media_source.py

## question to try

Question 1: Is Tough Love by avici in the libary?

Question 2: Organize the list with artist being in alphabetical order.

Question 3: Podcast created by William Shakespear


## AI tool use

I employed the use of Claude to help me in checking for error I might have miss, to write the entire section of ai_assistant.py, rag.py, and llm_client.py. Claude only aided me in reconmending me ideas in finish list, ex being if pandas or json would be a better storage for all my songs and albums.

##Data

Data can be found within Data_Storage folder in Library.json file. Only 15 items were added, 13 songs from my spotify playlist and 3 random podcast I made up. Feel free to add more songs or podcast. A possible idea could have been to add different files containing different items all within Data_Storage. 



