// src/components/call/CallPage.jsx
import { useEffect, useRef, useState } from "react";
import {
  LiveKitRoom,
  ControlBar,
  RoomAudioRenderer,
  useRoomContext,
} from "@livekit/components-react";
import "@livekit/components-styles";

import {
  RoomWrapper,
  VideoColumn,
  VideoTop,
  VideoFrame,
  OverlayLayer,
  BottomControls,
  AnalysisColumn,
  PlaceholderWrap,
  ShareCard,
  ShareText,
  ShareRow,
  ShareValue,
  CopyBtn,
} from "./CallPage.styled";

import DeepgramLiveSTT from "./stt/DeepgramLiveSTTControlled";
import MediapipeRemoteFacesGrid from "./MediapipeRemoteFacesGrid";
import { ConversationTimelineProvider } from "../../context/ConversationTimelineContext";

import { ENDPOINTS } from "../../config";
import { useAuthUser } from "../../context/AuthUserContext";
import MyVideoConference from "./MyVideoConference";
import CallAnalysisPanel from "./ai/CallAnalysisPanel";

export default function CallPage({ roomName, onLeave }) {
  return (
    <ConversationTimelineProvider>
      <CallPageInner roomName={roomName} onLeave={onLeave} />
    </ConversationTimelineProvider>
  );
}

function CallPageInner({ roomName, onLeave }) {
  const { auth } = useAuthUser();
  const accessToken = auth?.accessToken;
  const userIdentity = auth?.identity;

  const [token, setToken] = useState(null);
  const [serverUrl, setServerUrl] = useState(null);

  const leaveNotifiedRef = useRef(false);

  const shareText = roomName ? roomName : "";

  const handleCopy = async () => {
    if (!shareText) return;
    try {
      await navigator.clipboard.writeText(shareText);
    } catch (e) {
      console.error("Copy failed", e);
    }
  };

  // --- Uzimanje LiveKit tokena sa backend-a ---
  useEffect(() => {
    if (!accessToken || !roomName) return;
    let aborted = false;

    (async () => {
      setToken(null);
      setServerUrl(null);

      try {
        const res = await fetch(ENDPOINTS.TOKEN, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${accessToken}`,
          },
          body: JSON.stringify({ roomName, userIdentity }),
        });

        if (!res.ok) {
          console.error("Token error", await res.text());
          return;
        }

        const data = await res.json();
        if (!aborted) {
          setToken(data.token);
          setServerUrl(data.serverUrl);
        }
      } catch (err) {
        console.error("Token fetch failed", err);
      }
    })();

    return () => {
      aborted = true;
      leaveNotifiedRef.current = false;
    };
  }, [roomName, accessToken, userIdentity]);

  if (!accessToken) return <PlaceholderWrap>Nema tokena</PlaceholderWrap>;
  if (!token || !serverUrl) return <PlaceholderWrap>Učitavam…</PlaceholderWrap>;

  return (
    <LiveKitRoom
      key={`${roomName}-${userIdentity || ""}`} // forsiraj novi Room instance
      serverUrl={serverUrl}
      token={token}
      connect
      audio
      video
      style={{ flex: 1, display: "flex" }}
      onDisconnected={() => {
        if (!leaveNotifiedRef.current) {
          leaveNotifiedRef.current = true;
          onLeave?.(roomName);
        }
      }}
      onError={(err) => {
        console.error("LiveKitRoom error:", err);
        if (err?.name === "NotReadableError") {
          // Kamera zaglavljena / zauzeta – možeš staviti lepši UI umesto alert-a
          console.warn(
            "Kamera nije mogla da se pokrene (NotReadableError). Zatvori druge aplikacije ili osveži stranicu."
          );
        }
      }}
    >
      {/* Audio iz sobe */}
      <RoomAudioRenderer />

      {/* Sav layout ide u poseban komponent koji ima pristup useRoomContext */}
      <CallPageLayout
        roomName={roomName}
        shareText={shareText}
        onCopy={handleCopy}
      >
        <CallAnalysisPanel roomName={roomName} />
      </CallPageLayout>
    </LiveKitRoom>
  );
}

// Ovo je unutrašnji layout koji živi UNUTAR <LiveKitRoom>
// pa može bez problema da koristi useRoomContext
function CallPageLayout({ roomName, shareText, onCopy, children }) {
  const room = useRoomContext();

  // Agresivno čišćenje lokalnih trackova pri unmount-u
  useEffect(() => {
    return () => {
      if (!room) return;

      try {
        room.localParticipant.tracks.forEach((pub) => {
          const track = pub.track;
          if (track) {
            try {
              track.stop(); // stopiraj MediaStreamTrack (kamera/mikrofon)
            } catch (e) {
              console.warn("Error stopping track", e);
            }
          }
        });

        // osiguraj disconnect; višak je bezopasan, ali ovako čistimo sve
        try {
          room.disconnect();
        } catch (e) {
          console.warn("Error disconnecting room", e);
        }
      } catch (e) {
        console.warn("Cleanup error", e);
      }
    };
  }, [room]);

  return (
    <RoomWrapper>
      <VideoColumn>
        <VideoTop>
          <VideoFrame>
            <MyVideoConference />
            <OverlayLayer>
              <MediapipeRemoteFacesGrid />
            </OverlayLayer>
          </VideoFrame>
        </VideoTop>

        <BottomControls>
          <DeepgramLiveSTT language="en" />
          <ControlBar />
        </BottomControls>

        {roomName && (
          <ShareCard>
            <ShareText>
              Send this link or code to invite someone back to the meeting.
            </ShareText>
            <ShareRow>
              <ShareValue>{shareText}</ShareValue>
              <CopyBtn type="button" onClick={onCopy}>
                Copy
              </CopyBtn>
            </ShareRow>
          </ShareCard>
        )}
      </VideoColumn>

      {/* ANALYSIS SIDEBAR */}
      <AnalysisColumn>{children}</AnalysisColumn>
    </RoomWrapper>
  );
}
