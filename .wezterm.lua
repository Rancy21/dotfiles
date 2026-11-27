local wezterm = require 'wezterm'
local config = wezterm.config_builder()

-- Default shell 
config.default_prog = { 'wsl.exe -d FedoraLinux-45' }

-- Appearance
config.color_scheme = 'Catppuccin Mocha'
config.font = wezterm.font_with_fallback {
  'JetBrains Mono',
  'Symbols Nerd Font Mono',  -- built into WezTerm
}
config.font_size = 10.0
config.window_background_opacity = 0.95
config.harfbuzz_features = {'calt=0', 'clig=0', 'liga=0'}

-- Window
config.initial_cols = 120
config.initial_rows = 32
config.enable_tab_bar = true

-- Shell integration / behaviors
config.scrollback_lines = 10000
config.enable_scroll_bar = true

-- WSL launchers (optional)
config.launch_menu = {
  { label = 'PowerShell', args = { 'pwsh.exe' } },
  { label = 'WSL Ubuntu', args = { 'wsl.exe', '-d', 'FedoraLinux-45' } },
  { label = 'CMD',        args = { 'cmd.exe' } },
}

return config
