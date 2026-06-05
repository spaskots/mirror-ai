// context/ConversationTimelineContext.jsx
import { createContext, useContext } from "react";
import { useConversationTimeline } from "../utils/useConversationTimeline";

const ConversationTimelineContext = createContext(null);

export function ConversationTimelineProvider({ children }) {
  const timeline = useConversationTimeline(); // { speechEvents, bodyEvents, addSpeechEvent, addBodyEvent }

  return (
    <ConversationTimelineContext.Provider value={timeline}>
      {children}
    </ConversationTimelineContext.Provider>
  );
}

export function useConversationTimelineContext() {
  const ctx = useContext(ConversationTimelineContext);
  if (!ctx) {
    throw new Error("useConversationTimelineContext mora biti korišćen unutar ConversationTimelineProvider-a");
  }
  return ctx;
}
