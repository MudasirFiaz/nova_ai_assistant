# Nova AI – Offline Personal Voice Assistant

**Nova AI** is a Python-based personal voice assistant designed to make everyday computer interaction easier through natural language and voice commands. It combines a locally running Large Language Model (LLM), speech recognition, and text-to-speech technology to understand user requests, generate responses, and perform practical tasks on a Windows computer.

Nova uses **Ollama with the Qwen 2.5 (1.5B) model** to understand user instructions and decide which action to perform. It uses **Faster-Whisper** for speech-to-text conversion and **Piper TTS** with the Amy voice for natural voice responses.

### Key Features

- **Voice Interaction:** Accepts spoken commands and responds using a synthesized voice.
- **AI-Powered Understanding:** Understands natural language instructions using a locally running AI model.
- **File Management:** Searches for files across available drives, opens files, lists folder contents, renames files, copies files, and creates folders.
- **Application Control:** Opens and closes supported Windows applications.
- **Windows Settings Control:** Opens settings pages such as Wi-Fi, Bluetooth, Display, Sound, and Storage.
- **System Monitoring:** Retrieves computer specifications, RAM usage, storage information, and battery status.
- **Internet Search:** Searches online for information and displays relevant results.
- **Website Navigation:** Opens requested websites directly in the default browser.
- **Natural Voice Responses:** Separates detailed screen output from spoken responses, avoiding unnecessary reading of file paths, URLs, and technical information.

### Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Ollama | Local AI model execution |
| Qwen 2.5 (1.5B) | Natural language understanding |
| Faster-Whisper | Speech recognition |
| Piper TTS | Text-to-speech conversion |
| SoundDevice | Microphone audio recording |
| SciPy | Audio processing |
| Windows APIs and Python libraries | Computer and application control |
| DDGS | Internet search |

### Project Objective

The main objective of Nova AI is to develop a lightweight, locally operated personal assistant that reduces the need for manual computer operations. By combining voice interaction with AI-based decision-making and practical system automation, Nova provides a convenient way to control a computer using everyday language.

### Future Improvements

- Always-on voice activation using a custom wake word.
- More advanced application and system control.
- Improved conversational memory.
- Better context-aware responses.
- Enhanced speech recognition and response speed.
- A graphical user interface (GUI).

**Nova AI is an ongoing personal AI project focused on bringing intelligent, voice-controlled computer assistance to everyday desktop use.**
