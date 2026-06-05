// src/components/home/LeftMeetingScreen.jsx
import styled from "styled-components";

export default function LeftMeetingScreen({
  lastRoom,
  countdown,
  onRejoin,
  onReturnHome,
}) {
  return (
    <LeftScreenWrapper>
      <LeftHeaderRow>
        <CircleTimer>
          <span>{countdown}</span>
        </CircleTimer>
        <span>Returning to home screen</span>
      </LeftHeaderRow>

      <LeftMainBox>
        <LeftTitle>You&apos;ve left the meeting</LeftTitle>

        <LeftButtonsRow>
          <SecondaryBtn type="button" onClick={onRejoin} disabled={!lastRoom}>
            Rejoin
          </SecondaryBtn>
          <PrimaryBtn type="button" onClick={onReturnHome}>
            Return to home screen
          </PrimaryBtn>
        </LeftButtonsRow>
      </LeftMainBox>
    </LeftScreenWrapper>
  );
}

/* styles */

const LeftScreenWrapper = styled.div`
  width: 100%;
  max-width: 900px;
  margin-top: 40px;
`;

const LeftHeaderRow = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  color: #9ca3af;
  margin-bottom: 32px;
`;

const CircleTimer = styled.div`
  width: 32px;
  height: 32px;
  border-radius: 999px;
  border: 3px solid #2563eb;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: bold;
`;

const LeftMainBox = styled.div`
  text-align: center;
`;

const LeftTitle = styled.h1`
  font-size: 28px;
  font-weight: 600;
  margin-bottom: 24px;
`;

const LeftButtonsRow = styled.div`
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-bottom: 32px;
  flex-wrap: wrap;
`;

const PrimaryBtn = styled.button`
  padding: 10px 18px;
  border-radius: 999px;
  border: none;
  background: #2563eb;
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  min-width: 180px;
  transition: 0.15s ease-in-out;

  &:hover {
    background: #1d4ed8;
  }
`;

const SecondaryBtn = styled.button`
  padding: 10px 18px;
  border-radius: 999px;
  border: 1px solid #4b5563;
  background: transparent;
  color: #e5e7eb;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  min-width: 140px;
  transition: 0.15s ease-in-out;

  &:hover {
    background: rgba(255, 255, 255, 0.08);
  }

  &:disabled {
    opacity: 0.5;
    cursor: default;
  }
`;
