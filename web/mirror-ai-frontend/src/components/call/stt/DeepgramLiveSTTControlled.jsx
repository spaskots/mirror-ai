import { useState, useRef, useEffect } from "react";
import { useLocalParticipant, useTracks } from "@livekit/components-react";
import { Track } from "livekit-client";
import { createClient, LiveTranscriptionEvents } from "@deepgram/sdk";
import { useConversationTimelineContext } from "../../../context/ConversationTimelineContext";
import { ENDPOINTS } from "../../../config";
import styled from "styled-components";

export default function DeepgramLiveSTTControlled({ language = "sr" }) {
  const { addSpeechEvent, speechEvents } = useConversationTimelineContext();
  const { localParticipant } = useLocalParticipant();

  const audioTracks = useTracks(
    [{ source: Track.Source.Microphone, withPlaceholder: false }],
    { onlySubscribed: true }
  );

  const [status, setStatus] = useState("idle");
  const [partial, setPartial] = useState("");
  const [active, setActive] = useState(false);

  const tokenRef = useRef(null);
  const streamsRef = useRef(new Map());

  const cleanupStream = (trackId) => {
    const entry = streamsRef.current.get(trackId);
    if (!entry) return;
    const { conn, mr } = entry;

    try {
      if (mr && mr.state !== "inactive") mr.stop();
    } catch {}
    try {
      conn?.close();
    } catch {}

    streamsRef.current.delete(trackId);
  };

  const cleanupAllStreams = () => {
    for (const id of Array.from(streamsRef.current.keys())) {
      cleanupStream(id);
    }
  };

  const startSTT = async () => {
    try {
      if (active) return;
      setStatus("auth…");

      const res = await fetch(ENDPOINTS.DG_TOKEN, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ request: "live-stt" }),
      });

      const { token } = await res.json();
      if (!token) throw new Error("No Deepgram token");

      tokenRef.current = token;
      setStatus("connecting…");
      setActive(true);

      if (!localParticipant.isMicrophoneEnabled) {
        await localParticipant.setMicrophoneEnabled(true, {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        });
      }
    } catch (e) {
      setStatus("failed: " + e.message);
      setActive(false);
    }
  };

  const stopSTT = () => {
    cleanupAllStreams();
    tokenRef.current = null;
    setPartial("");
    setStatus("closed");
    setActive(false);
  };

  useEffect(() => cleanupAllStreams, []);

  useEffect(() => {
    if (!active) return;
    const token = tokenRef.current;
    if (!token) return;

    const currentTracks = [];
    for (const tRef of audioTracks) {
      const mst = tRef.publication?.track?.mediaStreamTrack;
      if (!mst) continue;

      const trackId = mst.id;
      currentTracks.push(trackId);

      if (streamsRef.current.has(trackId)) continue;

      const participant =
        tRef.participant || tRef.publication?.track?.participant;
      const participantName =
        participant?.name || participant?.identity || "Unknown";

      const dg = createClient(token);
      const conn = dg.listen.live({
        model: "nova-3",
        language,
        punctuate: true,
        smart_format: true,
        interim_results: true,
        diarize: false,
      });

      const entry = { conn, mr: null, participantName };
      streamsRef.current.set(trackId, entry);

      conn.on(LiveTranscriptionEvents.Open, () => {
        setStatus("streaming");

        const stream = new MediaStream([mst]);
        const mimeType = [
          "audio/webm;codecs=opus",
          "audio/webm",
          "audio/ogg;codecs=opus",
          "audio/ogg",
        ].find((t) => window.MediaRecorder?.isTypeSupported?.(t));

        const mr = new MediaRecorder(
          stream,
          mimeType ? { mimeType } : undefined
        );

        entry.mr = mr;

        mr.ondataavailable = async (e) => {
          if (!e.data?.size) return;
          const buf = await e.data.arrayBuffer();
          try {
            conn.send(buf);
          } catch {}
        };

        mr.start(250);
      });

      conn.on(LiveTranscriptionEvents.Transcript, (evt) => {
        const alt = evt?.channel?.alternatives?.[0];
        if (!alt) return;

        const text = alt.transcript;
        if (!text) return;

        const now = Date.now();
        const entry = streamsRef.current.get(trackId);
        if (!entry) return;

        if (!evt.is_final) {
          if (entry.utterStart == null) entry.utterStart = now;
          setPartial(`${entry.participantName}: ${text}`);
          return;
        }

        const event = {
          timeStart: entry.utterStart ?? now,
          timeEnd: now,
          speaker: entry.participantName,
          text,
        };

        addSpeechEvent(event);
        entry.utterStart = null;
        setPartial("");
      });

      conn.on(LiveTranscriptionEvents.Error, () => {
        setStatus("failed");
        cleanupStream(trackId);
      });

      conn.on(LiveTranscriptionEvents.Close, () => cleanupStream(trackId));
    }

    for (const trackId of Array.from(streamsRef.current.keys())) {
      if (!currentTracks.includes(trackId)) cleanupStream(trackId);
    }
  }, [audioTracks, active]);

  const formatTime = (ts) =>
    new Date(ts).toLocaleTimeString(undefined, {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });

  return (
    <STTContainer>
      <STTHeader>
        {!active ? (
          <STTButton onClick={startSTT}>Start STT</STTButton>
        ) : (
          <STTButton stop onClick={stopSTT}>
            Stop STT
          </STTButton>
        )}
        <STTStatus>Status: {status}</STTStatus>
      </STTHeader>

      <STTScrollArea>
        {speechEvents.map((ev, i) => (
          <STTEventWrapper key={i}>
            <div className="meta">
              [{formatTime(ev.timeStart)}] - [{formatTime(ev.timeEnd)}]{" "}
              {ev.speaker}
            </div>
            <div className="text">{ev.text}</div>
          </STTEventWrapper>
        ))}

        {!!partial && <STTPartial>{partial}</STTPartial>}
      </STTScrollArea>
    </STTContainer>
  );
}

/* ---------------------------------------------------------
   STYLED COMPONENTS
--------------------------------------------------------- */

const STTContainer = styled.div`
  width: 100%;
  border: 1px solid #1e293b;
  border-radius: 12px;
  background: #0f172a;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 10px;

  @media (max-width: 768px) {
    padding: 0;
  }
`;

const STTHeader = styled.div`
  display: flex;
  align-items: center;
  gap: 10px;
`;

const STTButton = styled.button`
  background: ${(p) => (p.stop ? "#dc2626" : "#2563eb")};
  padding: 6px 14px;
  border-radius: 6px;
  font-weight: 600;
  border: none;
  cursor: pointer;
  color: white;

  &:hover {
    opacity: 0.9;
  }
`;

const STTStatus = styled.div`
  font-size: 12px;
  opacity: 0.7;
  white-space: nowrap;
`;

const STTScrollArea = styled.div`
  background: black;
  border-radius: 6px;
  padding: 10px;
  min-height: 80px;
  max-height: 300px;
  overflow-y: auto;
  font-size: 13px;
  color: white;

  @media (max-width: 768px) {
    max-height: 220px;
  }
`;

const STTEventWrapper = styled.div`
  margin-bottom: 8px;

  .meta {
    font-size: 11px;
    opacity: 0.6;
  }

  .text {
    font-size: 13px;
  }
`;

const STTPartial = styled.div`
  margin-top: 10px;
  opacity: 0.5;
  font-style: italic;
`;
