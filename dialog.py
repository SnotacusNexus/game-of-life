"""Grid Size dialog — overlay with presets and custom input."""

import pygame
import config


class GridSizeDialog:
    """Overlay dialog for changing grid dimensions."""

    PRESETS = [(32, 32), (48, 48), (64, 64), (80, 64), (100, 80), (128, 128), (200, 150)]

    def __init__(self, current_rows, current_cols):
        self.active = True
        self.result = None
        self.rows = current_rows
        self.cols = current_cols
        self._font = pygame.font.SysFont('monospace', 16)
        self._title_font = pygame.font.SysFont('monospace', 20, bold=True)

        # Dialog rect
        dw, dh = 400, 320
        self.rect = pygame.Rect(
            (config.WINDOW_WIDTH - dw) // 2,
            (config.WINDOW_HEIGHT - dh) // 2,
            dw, dh
        )

        # Preset buttons
        self._preset_buttons = []
        x_offset = self.rect.x + 20
        y_offset = self.rect.y + 60
        for i, (pr, pc) in enumerate(self.PRESETS):
            if i > 0 and i % 3 == 0:
                x_offset = self.rect.x + 20
                y_offset += 40
            label = f"{pc}×{pr}"
            btn_rect = pygame.Rect(x_offset, y_offset, 110, 32)
            self._preset_buttons.append({
                'rect': btn_rect,
                'label': label,
                'rows': pr,
                'cols': pc,
                'hovered': False
            })
            x_offset += 120

        # Custom input fields
        self._input_active = None  # 'rows' or 'cols'
        self._input_rows = str(current_rows)
        self._input_cols = str(current_cols)
        self._input_rows_rect = pygame.Rect(self.rect.x + 120, y_offset + 50, 80, 30)
        self._input_cols_rect = pygame.Rect(self.rect.x + 280, y_offset + 50, 80, 30)

        # Action buttons
        self._ok_rect = pygame.Rect(self.rect.x + 80, self.rect.bottom - 50, 100, 32)
        self._cancel_rect = pygame.Rect(self.rect.x + 220, self.rect.bottom - 50, 100, 32)
        self._ok_hovered = False
        self._cancel_hovered = False

    def handle_event(self, event):
        if not self.active:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.active = False
                return
            if self._input_active == 'rows':
                if event.key == pygame.K_BACKSPACE:
                    self._input_rows = self._input_rows[:-1]
                elif event.unicode.isdigit():
                    self._input_rows += event.unicode
                elif event.key == pygame.K_TAB:
                    self._input_active = 'cols'
                elif event.key == pygame.K_RETURN:
                    self._apply_custom()
            elif self._input_active == 'cols':
                if event.key == pygame.K_BACKSPACE:
                    self._input_cols = self._input_cols[:-1]
                elif event.unicode.isdigit():
                    self._input_cols += event.unicode
                elif event.key == pygame.K_TAB:
                    self._input_active = 'rows'
                elif event.key == pygame.K_RETURN:
                    self._apply_custom()
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            # Check preset buttons
            for btn in self._preset_buttons:
                if btn['rect'].collidepoint(pos):
                    self.result = (btn['rows'], btn['cols'])
                    self.active = False
                    return

            # Check OK/Cancel
            if self._ok_rect.collidepoint(pos):
                self._apply_custom()
                return
            if self._cancel_rect.collidepoint(pos):
                self.active = False
                return

            # Check input fields
            if self._input_rows_rect.collidepoint(pos):
                self._input_active = 'rows'
            elif self._input_cols_rect.collidepoint(pos):
                self._input_active = 'cols'
            else:
                self._input_active = None

        if event.type == pygame.MOUSEMOTION:
            pos = event.pos
            self._ok_hovered = self._ok_rect.collidepoint(pos)
            self._cancel_hovered = self._cancel_rect.collidepoint(pos)
            for btn in self._preset_buttons:
                btn['hovered'] = btn['rect'].collidepoint(pos)

    def _apply_custom(self):
        try:
            r = int(self._input_rows) if self._input_rows else config.DEFAULT_ROWS
            c = int(self._input_cols) if self._input_cols else config.DEFAULT_COLS
            r = max(config.MIN_GRID_SIZE, min(config.MAX_GRID_SIZE, r))
            c = max(config.MIN_GRID_SIZE, min(config.MAX_GRID_SIZE, c))
            self.result = (r, c)
        except ValueError:
            self.result = (config.DEFAULT_ROWS, config.DEFAULT_COLS)
        self.active = False

    def draw(self, surface):
        if not self.active:
            return

        # Dim background
        overlay = pygame.Surface((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        overlay.set_alpha(160)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        # Dialog box
        pygame.draw.rect(surface, config.COLOR_DIALOG_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, config.COLOR_DIALOG_BORDER, self.rect, 2, border_radius=8)

        # Title
        title = self._title_font.render("Grid Size", True, config.COLOR_BUTTON_TEXT)
        title_rect = title.get_rect(centerx=self.rect.centerx, y=self.rect.y + 15)
        surface.blit(title, title_rect)

        # "Presets" label
        presets_label = self._font.render("Presets:", True, config.COLOR_STATUS_TEXT)
        surface.blit(presets_label, (self.rect.x + 20, self.rect.y + 40))

        # Preset buttons
        for btn in self._preset_buttons:
            color = config.COLOR_BUTTON_HOVER if btn['hovered'] else config.COLOR_BUTTON
            pygame.draw.rect(surface, color, btn['rect'], border_radius=4)
            pygame.draw.rect(surface, config.COLOR_DIALOG_BORDER, btn['rect'], 1, border_radius=4)
            label = self._font.render(btn['label'], True, config.COLOR_BUTTON_TEXT)
            label_rect = label.get_rect(center=btn['rect'].center)
            surface.blit(label, label_rect)

        # Custom input section
        custom_y = self._preset_buttons[-1]['rect'].bottom + 30
        custom_label = self._font.render("Custom:", True, config.COLOR_STATUS_TEXT)
        surface.blit(custom_label, (self.rect.x + 20, custom_y + 5))

        # "Cols:" label
        cols_label = self._font.render("Cols:", True, config.COLOR_STATUS_TEXT)
        surface.blit(cols_label, (self.rect.x + 20, custom_y + 55))
        surface.blit(self._font.render("Rows:", True, config.COLOR_STATUS_TEXT),
                     (self.rect.x + 200, custom_y + 55))

        # Input boxes
        for rect, active, text in [
            (self._input_cols_rect, self._input_active == 'cols', self._input_cols),
            (self._input_rows_rect, self._input_active == 'rows', self._input_rows),
        ]:
            color = config.COLOR_INPUT_BG
            pygame.draw.rect(surface, color, rect, border_radius=3)
            border_color = config.COLOR_ALIVE if active else config.COLOR_DIALOG_BORDER
            pygame.draw.rect(surface, border_color, rect, 2, border_radius=3)
            txt = self._font.render(text, True, config.COLOR_INPUT_TEXT)
            txt_rect = txt.get_rect(center=rect.center)
            surface.blit(txt, txt_rect)

        # OK / Cancel buttons
        for btn_rect, hovered, label in [
            (self._ok_rect, self._ok_hovered, 'Apply'),
            (self._cancel_rect, self._cancel_hovered, 'Cancel'),
        ]:
            color = config.COLOR_BUTTON_HOVER if hovered else config.COLOR_BUTTON
            pygame.draw.rect(surface, color, btn_rect, border_radius=4)
            pygame.draw.rect(surface, config.COLOR_DIALOG_BORDER, btn_rect, 1, border_radius=4)
            txt = self._font.render(label, True, config.COLOR_BUTTON_TEXT)
            txt_rect = txt.get_rect(center=btn_rect.center)
            surface.blit(txt, txt_rect)
