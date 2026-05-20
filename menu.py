"""Menu UI components — Button, Dropdown, MenuBar."""

import pygame
import config


class Button:
    """A clickable button with hover effect."""

    def __init__(self, rect, text, callback, color=None, hover_color=None, text_color=None):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.callback = callback
        self.color = color or config.COLOR_BUTTON
        self.hover_color = hover_color or config.COLOR_BUTTON_HOVER
        self.text_color = text_color or config.COLOR_BUTTON_TEXT
        self._hovered = False
        self._font = pygame.font.SysFont('monospace', 14, bold=True)
        self._render_text()

    def _render_text(self):
        self._text_surf = self._font.render(self.text, True, self.text_color)
        self._text_rect = self._text_surf.get_rect(center=self.rect.center)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self._hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._hovered:
                self.callback()
                return True
        return False

    def draw(self, surface):
        color = self.hover_color if self._hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=4)
        pygame.draw.rect(surface, config.COLOR_MENU_BORDER, self.rect, 1, border_radius=4)
        surface.blit(self._text_surf, self._text_rect)

    def set_text(self, text):
        self.text = text
        self._render_text()


class Dropdown:
    """A dropdown menu that opens on click."""

    def __init__(self, rect, text, items, callback):
        self.button = Button(rect, f"{text} ▼", self._toggle, config.COLOR_BUTTON, config.COLOR_BUTTON_HOVER)
        self.base_text = text
        self.items = items
        self.callback = callback
        self._open = False
        self._item_buttons = []
        self._build_items()

    def _build_items(self):
        self._item_buttons = []
        x = self.button.rect.x
        y = self.button.rect.bottom + 2
        for i, item in enumerate(self.items):
            btn = Button(
                (x, y + i * 28, max(self.button.rect.w, 160), 26),
                item, lambda i=i: self._select(i)
            )
            self._item_buttons.append(btn)

    def _toggle(self):
        self._open = not self._open

    def _select(self, idx):
        # Keep dropdown open so user can pick another pattern right away
        self.callback(idx)

    def handle_event(self, event):
        consumed = False
        if self.button.handle_event(event):
            consumed = True
        if self._open:
            for btn in self._item_buttons:
                if btn.handle_event(event):
                    consumed = True
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Close if clicked outside dropdown area
                if not self.button.rect.collidepoint(event.pos) and \
                   not any(b.rect.collidepoint(event.pos) for b in self._item_buttons):
                    self._open = False
        return consumed

    def draw(self, surface):
        self.button.draw(surface)
        if self._open:
            # Draw backdrop for dropdown items
            if self._item_buttons:
                total_h = self._item_buttons[-1].rect.bottom - self._item_buttons[0].rect.top + 4
                bg_rect = pygame.Rect(
                    self._item_buttons[0].rect.x - 2,
                    self._item_buttons[0].rect.y - 2,
                    max(self.button.rect.w, 160) + 4,
                    total_h
                )
                pygame.draw.rect(surface, config.COLOR_DIALOG_BG, bg_rect, border_radius=4)
                pygame.draw.rect(surface, config.COLOR_DIALOG_BORDER, bg_rect, 1, border_radius=4)
            for btn in self._item_buttons:
                btn.draw(surface)

    def set_text(self, text):
        self.base_text = text
        self.button.set_text(f"{text} ▼")


class MenuBar:
    """Horizontal menu bar with buttons and dropdowns."""

    def __init__(self, buttons, dropdowns=None):
        self.buttons = buttons
        self.dropdowns = dropdowns or []

    def handle_event(self, event):
        consumed = False
        for btn in self.buttons:
            if btn.handle_event(event):
                consumed = True
        for dd in self.dropdowns:
            if dd.handle_event(event):
                consumed = True
        return consumed

    def draw(self, surface):
        # Menu bar background
        bar_rect = pygame.Rect(0, 0, config.WINDOW_WIDTH, config.MENU_HEIGHT)
        pygame.draw.rect(surface, config.COLOR_MENU_BG, bar_rect)
        pygame.draw.line(surface, config.COLOR_MENU_BORDER,
                         (0, config.MENU_HEIGHT - 1),
                         (config.WINDOW_WIDTH, config.MENU_HEIGHT - 1), 2)
        for btn in self.buttons:
            btn.draw(surface)
        for dd in self.dropdowns:
            dd.draw(surface)
