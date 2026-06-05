// src/components/call/CallPage.styled.js
import styled from "styled-components";

/* ----------------------------------------------------
   GLAVNI KONTEJNER – ceo LiveKit layout
---------------------------------------------------- */
export const RoomWrapper = styled.div`
  flex: 1;
  display: flex;
  flex-direction: row;
  width: 100%;
  height: 100%;

  @media (max-width: 768px) {
    flex-direction: column; /* mobilni: sve ide vertikalno */
  }
`;

/* ----------------------------------------------------
   LEVI DEO – video + overlay + STT + ControlBar
---------------------------------------------------- */
export const VideoColumn = styled.div`
  flex: 4 1 0;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: #020617;

  @media (max-width: 768px) {
    order: 1;
    flex: unset;
    width: 100%;
    //height: 100%;
  }
`;

export const VideoTop = styled.div`
  flex: 1;
  position: relative;
  padding: 8px;

  @media (max-width: 768px) {
    padding: 6px;
    //height: 60vh; /* mobilni: 60% visine ekrana */
  }
`;

export const VideoFrame = styled.div`
  width: 100%;
  height: 100%;
  border-radius: 16px;
  overflow: hidden;
  background: #000;
  position: relative;
`;

export const OverlayLayer = styled.div`
  position: absolute;
  inset: 0;
  pointer-events: none;
`;

/* ----------------------------------------------------
   DOLE – STT + ControlBar
---------------------------------------------------- */
export const BottomControls = styled.div`
  padding: 8px 12px 12px;
  display: flex;
  //flex-direction: column;
  gap: 8px;
  border-top: 1px solid rgba(148, 163, 184, 0.25);

  @media (max-width: 768px) {
    padding: 8px 10px;
    flex-direction: column;
  }
`;

/* ----------------------------------------------------
   DESNI DEO – AI analizator sidebar
---------------------------------------------------- */
export const AnalysisColumn = styled.div`
  flex: 1.5 1 0;
  min-width: 0;
  height: 100%;
  background: #080b12;
  color: #fff;
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  border-left: 1px solid rgba(148, 163, 184, 0.25);

  @media (max-width: 768px) {
    background-color: yellow;
    width: 100%;
    order: 2; /* mobilni: ispod videa */
    height: auto;
    border-left: none;
    border-top: 1px solid rgba(148, 163, 184, 0.25);

    padding: 0;
  }
`;

/* ----------------------------------------------------
   PLACEHOLDER
---------------------------------------------------- */
export const PlaceholderWrap = styled.div`
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  padding: 16px;
`;

/* SHARE */

export const ShareCard = styled.div`
  border-radius: 16px;
  background: #020617;
  text-align: left;
`;

export const ShareTitle = styled.div`
  font-weight: 500;
  margin-bottom: 6px;
`;

export const ShareText = styled.div`
  font-size: 14px;
  color: #d1d5db;
  margin-bottom: 12px;
`;

export const ShareRow = styled.div`
  display: flex;
  gap: 8px;
  align-items: center;
`;

export const ShareValue = styled.div`
  //flex: 1;
  padding: 8px 10px;
  border-radius: 8px;
  background: #020617;
  border: 2px solid #4b5563;
  font-size: 16px;
  color: #e5e7eb;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
`;

export const CopyBtn = styled.button`
  padding: 8px 12px;
  border-radius: 999px;
  border: 1px solid #4b5563;
  background: #111827;
  color: #e5e7eb;
  font-size: 13px;
  cursor: pointer;
  white-space: nowrap;

  &:hover {
    background: #1f2937;
  }
`;
