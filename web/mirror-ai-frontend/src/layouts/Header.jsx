import styled from "styled-components";

export default function Header({ auth, onLogout }) {
  return (
    <HeaderBar>
      <Left>
        <Logo>Mirror Call</Logo>
      </Left>

      <Right>
        <UserEmail>{auth.email}</UserEmail>
        <LogoutButton onClick={onLogout}>Logout</LogoutButton>
      </Right>
    </HeaderBar>
  );
}

//
// STYLES
//

const HeaderBar = styled.header`
  padding: 12px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  background: rgba(0, 0, 0, 0.3);
`;

const Left = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
`;

const Right = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
`;

const Logo = styled.div`
  font-weight: 600;
  font-size: 18px;
`;

const UserEmail = styled.span`
  font-size: 13px;
  opacity: 0.8;
`;

const LogoutButton = styled.button`
  padding: 6px 10px;
  border-radius: 999px;
  border: 1px solid #4b5563;
  background: transparent;
  color: #e5e7eb;
  font-size: 12px;
  cursor: pointer;
  transition: 0.2s ease;

  &:hover {
    background: rgba(255, 255, 255, 0.08);
  }
`;
