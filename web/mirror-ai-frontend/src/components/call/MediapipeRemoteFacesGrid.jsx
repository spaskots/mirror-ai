// MediapipeRemoteFacesGrid.jsx
// Prati sve REMOTE kamere pomoću useTracks i za svaku crta overlay.
import { useTracks } from "@livekit/components-react";
import { Track } from "livekit-client";
import RemotePoseOverlay from "./RemotePoseOverlay";

export default function MediapipeRemoteFacesGrid() {
  // hvata sve remote camera source-ove
  const tracks = useTracks(
    [{ source: Track.Source.Camera, withPlaceholder: false }],
    { onlySubscribed: true }
  );

  const remote = tracks.filter((tr) => !tr.participant.isLocal);

  if (!remote.length) {
    return null;
  }

  return (
    <>
      {remote.map((tr) => {
        const lkTrack = tr.publication?.track; // RemoteVideoTrack
        if (!lkTrack) return null;

        return (
          <RemotePoseOverlay
            key={
              tr.publication?.trackSid ||
              tr.publication?.trackName ||
              tr.participant.sid
            }
            remoteVideoTrack={lkTrack}
            subject={tr.participant.name || tr.participant.identity}
          />
        );
      })}
    </>
  );
}
