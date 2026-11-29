import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it } from 'vitest';
import App from './App';

function setViewport(width: number, height: number) {
  act(() => {
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: width,
    });
    Object.defineProperty(window, 'innerHeight', {
      writable: true,
      configurable: true,
      value: height,
    });
    window.dispatchEvent(new Event('resize'));
  });
}

describe('JodaChess PWA Shell', () => {
  beforeEach(() => {
    window.history.replaceState(null, '', '/play?mode=sparring&level=1');
    setViewport(844, 390);
  });

  it('shows PortraitGuard on <= 900px portrait viewports and hides on landscape', async () => {
    setViewport(390, 844);
    render(<App />);
    expect(screen.getByRole('heading', { name: /rotate your phone/i })).toBeInTheDocument();
    expect(screen.queryByRole('main', { name: /play arena/i })).not.toBeInTheDocument();

    setViewport(844, 390);
    await waitFor(() => {
      expect(screen.queryByRole('heading', { name: /rotate your phone/i })).not.toBeInTheDocument();
    });
    expect(screen.getByRole('main', { name: /play arena/i })).toBeInTheDocument();
  });

  it('opens Visual Aids popover and dismisses via Escape and click-outside', async () => {
    const user = userEvent.setup();
    render(<App />);

    const aidsButton = screen.getByRole('button', { name: /visual aids settings/i });
    await user.click(aidsButton);
    expect(screen.getByRole('dialog', { name: /beginner visual aids/i })).toBeInTheDocument();

    await user.keyboard('{Escape}');
    expect(screen.queryByRole('dialog', { name: /beginner visual aids/i })).not.toBeInTheDocument();

    await user.click(aidsButton);
    expect(screen.getByRole('dialog', { name: /beginner visual aids/i })).toBeInTheDocument();

    fireEvent.pointerDown(document.body);
    await waitFor(() => {
      expect(screen.queryByRole('dialog', { name: /beginner visual aids/i })).not.toBeInTheDocument();
    });
  });

  it('opens Account Menu, navigates to Admin Feedback, and dismisses toast banner', async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole('button', { name: /account menu/i }));
    const accountDialog = screen.getByRole('dialog', { name: /account menu/i });
    expect(accountDialog).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /admin feedback dashboard/i }));
    expect(window.location.pathname).toBe('/admin/feedback');
    expect(window.location.search).toBe('?filter=all');
    expect(screen.getByRole('main', { name: /admin feedback dashboard/i })).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /back to board/i }));
    expect(window.location.pathname).toBe('/play');

    await user.click(screen.getByRole('button', { name: /switch language/i }));
    const toast = screen.getByRole('status');
    expect(toast).toHaveTextContent(/українську/i);

    await user.click(screen.getByRole('button', { name: /закрити сповіщення/i }));
    expect(screen.queryByRole('status')).not.toBeInTheDocument();
  });
});
