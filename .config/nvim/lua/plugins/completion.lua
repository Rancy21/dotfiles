-- lua/plugins/completion.lua
return {
	{
		"saghen/blink.cmp",
		version = "1.*", -- tracks the same tag range as vim.version.range '1.*'
		dependencies = {
			{
				"L3MON4D3/LuaSnip",
				version = "2.*",
				config = function()
					require("luasnip").setup({})
					-- load premade snippets if you install friendly-snippets:
					-- `friendly-snippets` contains a variety of premade snippets
					-- require("luasnip.loaders.from_vscode").lazy_load()
				end,
			},
			-- "rafamadriz/friendly-snippets",
		},
		config = function()
			require("blink.cmp").setup({
				-- 'default' (recommended) for mappings similar to built-in completions
				--   <c-y> to accept ([y]es) the completion.
				--    This will auto-import if your LSP supports it.
				--    This will expand snippets if the LSP sent a snippet.
				-- 'super-tab' for tab to accept
				-- 'enter' for enter to accept
				-- 'none' for no mappings
				--
				-- For an understanding of why the 'default' preset is recommended,
				-- you will need to read `:help ins-completion`
				--
				-- No, but seriously. Please read `:help ins-completion`, it is really good!
				--
				-- All presets have the following mappings:
				-- <tab>/<s-tab>: move to right/left of your snippet expansion
				-- <c-space>: Open menu or open docs if already open
				-- <c-n>/<c-p> or <up>/<down>: Select next/previous item
				-- <c-e>: Hide menu
				-- <c-k>: Toggle signature help
				--
				-- See `:help blink-cmp-config-keymap` for defining your own keymap
				keymap = {
					preset = "none",
					["<Tab>"] = { "select_next", "fallback" },
					["<S-Tab>"] = { "select_prev", "fallback" },
					["<Enter>"] = { "accept", "fallback" },
					["<C-e>"] = { "cancel", "fallback" },
					["<C-Space>"] = { "show", "show_documentation", "hide_documentation" },
					["<C-k>"] = { "show_signature", "hide_signature", "fallback" },
				},

				appearance = {
					-- 'mono' (default) for 'Nerd Font Mono' or 'normal' for 'Nerd Font'
					-- Adjusts spacing to ensure icons are aligned
					nerd_font_variant = "mono",
				},

				completion = {
					-- By default, you may press `<c-space>` to show the documentation.
					-- Optionally, set `auto_show = true` to show the documentation after a delay.
					documentation = { auto_show = false, auto_show_delay_ms = 500 },
					list = { selection = { preselect = false } },
				},

				sources = {
					default = { "lsp", "path", "snippets" },
				},

				snippets = { preset = "luasnip" },

				-- Blink.cmp includes an optional, recommended rust fuzzy matcher,
				-- which automatically downloads a prebuilt binary when enabled.
				--
				-- By default, we use the Lua implementation instead, but you may enable
				-- the rust implementation via `'prefer_rust_with_warning'`
				--
				-- See `:help blink-cmp-config-fuzzy` for more information

				fuzzy = { implementation = "lua" },

				-- Shows a signature help window while you type arguments for a function
				signature = { enabled = true },
			})
		end,
	},
}
