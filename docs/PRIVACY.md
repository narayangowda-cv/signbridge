# Privacy & Security Specification

1. **Local-First Processing:** Camera frames, video feeds, and MediaPipe hand landmarks are processed locally inside the browser. They are never transmitted to external servers or AI APIs.
2. **AI Text Assistance:** Google Gemini API is used strictly for text-to-text phrasing assistance. Camera frames or hand landmark vectors are never sent to Gemini.
3. **Opt-In Local History:** User conversation history is stored locally in browser storage with clear-history controls.
