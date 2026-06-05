// useConversationTimeline.js
import { useState, useCallback } from "react";

export function useConversationTimeline() {
  const [speechEvents, setSpeechEvents] = useState([]);
  const [bodySegments, setBodySegments] = useState({});
  // bodySegments: { [subject]: { face:[], pose:[], leftHand:[], rightHand:[], gaze:[] } }

  const addSpeechEvent = useCallback(
    ({ timeStart, timeEnd, speaker, text, ...rest }) => {
      setSpeechEvents((prev) => [
        ...prev,
        {
          timeStart,
          timeEnd,
          speaker,
          text,
          ...rest,
        },
      ]);
    },
    []
  );

  // 🔥 ovo zamenjuje addBodyEvent
  const updateBodySegments = useCallback((subject, segments) => {
    setBodySegments((prev) => ({
      ...prev,
      [subject]: segments,
    }));
  }, []);

  return {
    speechEvents,
    bodySegments,
    addSpeechEvent,
    updateBodySegments,
  };
}
