// src/components/call/MyVideoConference.jsx
import { ParticipantTile, useTracks } from "@livekit/components-react";
import { Track } from "livekit-client";
import styled from "styled-components";

function trackKey(t) {
  return `${t.participant.sid}-${t.source}`;
}

export default function MyVideoConference() {
  const tracks = useTracks(
    [
      { source: Track.Source.Camera, withPlaceholder: true },
      { source: Track.Source.ScreenShare, withPlaceholder: false },
    ],
    { onlySubscribed: false }
  );

  const screenShares = tracks.filter(
    (t) => t.source === Track.Source.ScreenShare
  );
  const cameras = tracks.filter((t) => t.source === Track.Source.Camera);

  const cameraCount = cameras.length;

  return (
    <Wrapper>
      {/* SCREEN SHARE GORE (AKO POSTOJI) */}
      {screenShares.length > 0 && (
        <ScreenShareSection>
          {screenShares.map((t) => (
            <ScreenShareTile key={trackKey(t)}>
              <ParticipantTile
                trackRef={t}
                showParticipantName
                disableSpeakingIndicator
              />
            </ScreenShareTile>
          ))}
        </ScreenShareSection>
      )}

      {/* LAYOUT ZA KAMERE */}
      {cameraCount === 1 && (
        <SingleCamSection>
          <SingleCamTile>
            <ParticipantTile
              trackRef={cameras[0]}
              showParticipantName
              // ovde možemo kasnije dodati mute, controls itd.
            />
          </SingleCamTile>
        </SingleCamSection>
      )}

      {cameraCount === 2 && (
        <TwoCamSection>
          {cameras.map((t) => (
            <TwoCamTile key={trackKey(t)}>
              <ParticipantTile trackRef={t} showParticipantName />
            </TwoCamTile>
          ))}
        </TwoCamSection>
      )}

      {cameraCount > 2 && (
        <Grid>
          {cameras.map((t) => (
            <CamTile key={trackKey(t)}>
              <ParticipantTile trackRef={t} showParticipantName />
            </CamTile>
          ))}
        </Grid>
      )}
    </Wrapper>
  );
}

/* ================= STYLED ================= */

const Wrapper = styled.div`
  width: 100%;
  height: 100%;
  min-height: 80vh;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 8px;
  box-sizing: border-box;
  background: #05060a;
`;

/* SCREEN SHARE */

const ScreenShareSection = styled.div`
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
  background: black;
  max-height: 60vh;
`;

const ScreenShareTile = styled.div`
  width: 100%;
  height: 100%;

  video {
    width: 100%;
    height: 100%;
    object-fit: contain; /* da share ne secka sadržaj */
    background: black;
  }
`;

/* SINGLE CAMERA – JEDAN VELIKI TILE */

const SingleCamSection = styled.div`
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
`;

const SingleCamTile = styled.div`
  width: 100%;
  max-width: 1200px;
  border-radius: 16px;
  overflow: hidden;
  background: black;
  min-height: 70vh; /* tražio si da main bude visok na telefonu */

  @media (min-width: 768px) {
    aspect-ratio: 16 / 9;
    min-height: auto;
  }

  video {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
`;

/* DVE KAMERE – STACK NA MOB, SIDE-BY-SIDE NA DESKTOPU */

const TwoCamSection = styled.div`
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 8px;

  @media (min-width: 768px) {
    flex-direction: row;
    height: 100%;
  }
`;

const TwoCamTile = styled.div`
  position: relative;
  flex: 1 1 0;
  border-radius: 12px;
  overflow: hidden;
  background: black;
  min-height: 35vh;

  @media (min-width: 768px) {
    aspect-ratio: 16 / 9;
    min-height: auto;
  }

  video {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
`;

/* GRID ZA 3+ KAMERA */

const Grid = styled.div`
  width: 100%;
  display: grid;
  gap: 8px;

  grid-template-columns: 1fr;

  @media (min-width: 600px) {
    grid-template-columns: repeat(2, 1fr);
  }

  @media (min-width: 1024px) {
    grid-template-columns: repeat(3, 1fr);
  }
`;

const CamTile = styled.div`
  position: relative;
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
  background: black;
  min-height: 30vh;

  @media (min-width: 600px) {
    aspect-ratio: 16 / 9;
    min-height: auto;
  }

  video {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
`;
