-- lua/plugins/formatting.lua
return {
	{
		"stevearc/conform.nvim",
		config = function()
			require("conform").setup({
				notify_on_error = false,
				format_on_save = function(bufnr)
					-- enable autoformat-on-save only for these filetypes:
					local enabled_filetypes = {
						lua = true,
						python = true,
					}
					if enabled_filetypes[vim.bo[bufnr].filetype] then
						return { timeout_ms = 500 }
					else
						return nil
					end
				end,
				default_format_opts = {
					lsp_format = "fallback", -- use external formatters if configured below, otherwise LSP formatting
				},
				-- specify external formatters in here
				formatters_by_ft = {
					-- rust = { "rustfmt" },
					-- python = { "isort", "black" },
					-- javascript = { "prettierd", "prettier", stop_after_first = true },
					c = { "clang-format" },
					cpp = { "clang-format" },
					python = { "ruff_organize_imports", "ruff_format" },
					go = { "goimports", "gofumpt" },
					javascript = { "prettierd", "prettier", stop_after_first = true },
					typescript = { "prettierd", "prettier", stop_after_first = true },
					javascriptreact = { "prettierd", "prettier", stop_after_first = true },
					typescriptreact = { "prettierd", "prettier", stop_after_first = true },
					json = { "prettierd", "prettier", stop_after_first = true },
					css = { "prettierd", "prettier", stop_after_first = true },
					html = { "prettierd", "prettier", stop_after_first = true },
				},
			})

			vim.keymap.set({ "n", "v" }, "<leader>f", function()
				require("conform").format({ async = true })
			end, { desc = "[F]ormat buffer" })
		end,
	},
}
