#!/usr/bin/env python3
"""
Enhanced markdown auto-formatter for pre-commit hook.
Fixes common markdown formatting issues and ensures one sentence per line.

Key features:
- Converts to one sentence per line for better diffs
- Fixes inline lists that should be on separate lines
- Preserves protected content (code blocks, citations, math, tables)
- Fixes spacing around bullets and numbered lists
- Handles citation formatting issues
- Preserves cross-references
"""

import argparse
import os
import re
import sys


class MarkdownFormatter:
    """Comprehensive markdown formatter with protected content preservation."""

    # Protected patterns that should not be modified
    # Order matters! More specific patterns should come first
    PROTECTED_PATTERNS = [
        # Code blocks - must be first
        (r"```[^\n]*\n.*?\n```", "code_block"),
        # Block math
        (r"\$\$[^$]+\$\$", "block_math"),
        # Tables (full table blocks)
        (r"^\|.*\|.*$(?:\n^\|.*\|.*$)*", "table"),
        # Citations - bracket form MUST come before bare form to avoid overlaps
        (r"\[@[^\]]+\]", "citation_bracket"),
        # Cross-references - more specific than bare citations
        (r"@(?:fig|tbl|sec|eq)-[\w-]+", "cross_ref"),
        # Bare citations - must be after bracket citations and cross-refs
        (r"@\w+(?:\[\w*\])?", "citation_bare"),
        # Inline math
        (r"\$[^$\n]+\$", "inline_math"),
        # Inline code
        (r"`[^`\n]+`", "inline_code"),
        # Images
        (r"!\[[^\]]*\]\([^)]+\)(?:\{[^}]+\})?", "image"),
        # Links
        (r"\[[^\]]+\]\([^)]+\)", "link"),
        # HTML comments
        (r"<!--.*?-->", "html_comment"),
    ]

    def __init__(self):
        self.protected_regions = []
        self.placeholders = {}

    def format_file(self, filepath: str) -> bool:
        """Format a markdown file. Returns True if changes were made."""
        with open(filepath, encoding="utf-8") as f:
            content = f.read()

        original = content
        formatted = self.format_content(content)

        if formatted != original:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(formatted)
            return True
        return False

    def format_content(self, content: str) -> str:
        """Apply all formatting rules to content."""
        # Extract and protect special content
        content = self._extract_protected_content(content)

        # Apply formatting fixes
        content = self._fix_inline_lists(content)
        content = self._fix_inline_citations(content)
        content = self._add_spacing_around_lists(content)
        content = self._apply_one_sentence_per_line(content)
        content = self._fix_heading_spacing(content)
        content = self._normalize_blank_lines(content)

        # Restore protected content
        content = self._restore_protected_content(content)

        return content

    def _extract_protected_content(self, content: str) -> str:
        """Extract and replace protected content with placeholders."""
        self.protected_regions = []
        self.placeholders = {}

        # Track all matches with their positions
        all_matches = []

        for pattern, ptype in self.PROTECTED_PATTERNS:
            flags = re.MULTILINE if ptype in ["table", "html_comment"] else re.DOTALL

            for match in re.finditer(pattern, content, flags):
                all_matches.append((match.start(), match.end(), match.group(0), ptype))

        # Sort by start position
        all_matches.sort(key=lambda x: x[0])

        # Remove overlapping matches - keep only the first (most specific) match
        non_overlapping = []
        last_end = -1

        for start, end, text, ptype in all_matches:
            # Skip if this match overlaps with a previous one
            if start < last_end:
                continue
            non_overlapping.append((start, end, text, ptype))
            last_end = end

        # Create placeholders for non-overlapping matches
        for start, end, text, ptype in non_overlapping:
            placeholder = f"__PROTECTED_{len(self.placeholders)}_{ptype.upper()}__"
            self.placeholders[placeholder] = text
            self.protected_regions.append((start, end, placeholder))

        # Sort by start position in reverse for replacement
        self.protected_regions.sort(key=lambda x: x[0], reverse=True)

        # Replace protected content with placeholders
        for start, end, placeholder in self.protected_regions:
            content = content[:start] + placeholder + content[end:]

        return content

    def _restore_protected_content(self, content: str) -> str:
        """Restore protected content from placeholders."""
        # Sort placeholders by length (longest first) to avoid partial replacements
        sorted_placeholders = sorted(
            self.placeholders.items(), key=lambda x: len(x[0]), reverse=True
        )

        for placeholder, original in sorted_placeholders:
            content = content.replace(placeholder, original)

        return content

    def _fix_inline_lists(self, content: str) -> str:
        """Fix lists that appear inline when they should be on separate lines."""
        lines = content.split("\n")
        fixed_lines = []

        for line in lines:
            # Skip if line is already a list item
            if re.match(r"^\s*[-*+]\s+", line) or re.match(r"^\s*\d+[.)]\s+", line):
                fixed_lines.append(line)
                continue

            # Pattern for inline bullets: "text - item1 - item2"
            # But not em-dashes: "text -- continuation"
            if " - " in line and "--" not in line:
                # Check if we have multiple bullets inline
                parts = line.split(" - ")
                if len(parts) > 2:  # Multiple items
                    # First part is the lead text
                    fixed_lines.append(parts[0].rstrip())
                    fixed_lines.append("")
                    # Rest are bullet items
                    for item in parts[1:]:
                        fixed_lines.append(f"- {item.strip()}")
                    continue

            # Pattern for inline numbered lists
            # Look for: "text 1. item 2. item" or "text 1) item 2) item"
            if re.search(r"\s\d+[.)]\s+.*\s+\d+[.)]\s+", line):
                # Split out the numbered items
                parts = re.split(r"(\d+[.)]\s+)", line)
                if len(parts) > 3:
                    lead_text = parts[0].strip()
                    if lead_text and not lead_text.endswith(":"):
                        fixed_lines.append(lead_text)
                        fixed_lines.append("")
                    elif lead_text:
                        fixed_lines.append(lead_text)
                        fixed_lines.append("")

                    # Reconstruct numbered items
                    i = 1
                    while i < len(parts) - 1:
                        if re.match(r"\d+[.)]\s+", parts[i]):
                            item_text = parts[i] + (parts[i + 1] if i + 1 < len(parts) else "")
                            fixed_lines.append(item_text.strip())
                            i += 2
                        else:
                            i += 1
                    continue

            fixed_lines.append(line)

        return "\n".join(fixed_lines)

    def _fix_inline_citations(self, content: str) -> str:
        """Fix citations that got merged inline with text."""
        lines = content.split("\n")
        fixed_lines = []

        for line in lines:
            # Fix patterns like "text@cite" -> "text @cite"
            line = re.sub(r"([a-zA-Z])(@[a-zA-Z])", r"\1 \2", line)

            # Fix patterns like "text[@cite" -> "text [@cite"
            line = re.sub(r"([a-zA-Z])(\[@)", r"\1 \2", line)

            # Fix patterns like "]text" -> "] text"
            line = re.sub(r"(\])([a-zA-Z])", r"\1 \2", line)

            # Also handle our protected citation placeholders getting glued to words
            # e.g., "word__PROTECTED_0_CITATION_BRACKET__" or
            # "__PROTECTED_0_CITATION_BRACKET__word"
            line = re.sub(
                r"([A-Za-z])(__(?:PROTECTED)_\d+_(?:CITATION_BRACKET|CITATION_BARE)__)",
                r"\1 \2",
                line,
            )
            line = re.sub(
                r"(__(?:PROTECTED)_\d+_(?:CITATION_BRACKET|CITATION_BARE)__)([A-Za-z])",
                r"\1 \2",
                line,
            )

            fixed_lines.append(line)

        return "\n".join(fixed_lines)

    def _add_spacing_around_lists(self, content: str) -> str:
        """Ensure proper spacing before and after lists."""
        lines = content.split("\n")
        fixed_lines = []

        for i, line in enumerate(lines):
            # Add current line
            fixed_lines.append(line)

            # Check if we need spacing after this line
            if i + 1 < len(lines):
                next_line = lines[i + 1]
                current_is_text = (
                    line.strip()
                    and not self._is_list_item(line)
                    and not line.strip().startswith("#")
                    and "__PROTECTED_" not in line
                )
                next_is_list = self._is_list_item(next_line)

                # Add blank line between text and list
                if current_is_text and next_is_list:
                    # Check if current line ends with colon
                    if not line.strip().endswith(":"):
                        fixed_lines.append("")
                    elif i + 2 < len(lines) and lines[i + 2].strip() == "":
                        # Already has blank line after colon
                        pass
                    else:
                        fixed_lines.append("")

        return "\n".join(fixed_lines)

    def _is_list_item(self, line: str) -> bool:
        """Check if a line is a list item."""
        stripped = line.strip()
        return (
            stripped.startswith(("-", "*", "+")) and len(stripped) > 2 and stripped[1] == " "
        ) or bool(re.match(r"^\d+[.)]\s+", stripped))

    def _apply_one_sentence_per_line(self, content: str) -> str:
        """Convert to one sentence per line for better diffs."""
        lines = content.split("\n")
        formatted_lines = []

        for line in lines:
            # Skip empty lines, headers, lists, and protected content
            if (
                not line.strip()
                or line.strip().startswith("#")
                or self._is_list_item(line)
                or "__PROTECTED_" in line
                or line.strip().startswith("|")  # Table rows
                or line.strip().startswith(">")  # Blockquotes
                or re.match(r"^:{1,6}$", line.strip())
            ):  # Table caption marker
                formatted_lines.append(line)
                continue

            # Handle lines that are part of a paragraph
            sentences = self._split_into_sentences(line)
            formatted_lines.extend(sentences)

        return "\n".join(formatted_lines)

    def _split_into_sentences(self, text: str) -> list[str]:
        """Split text into sentences, preserving special patterns."""
        if not text.strip():
            return [text]

        # Patterns that indicate sentence endings
        # Handle common abbreviations and special cases
        abbreviations = {
            "Dr",
            "Mr",
            "Mrs",
            "Ms",
            "Prof",
            "Sr",
            "Jr",
            "Ph.D",
            "M.D",
            "B.A",
            "M.A",
            "B.S",
            "M.S",
            "vs",
            "etc",
            "i.e",
            "e.g",
            "cf",
            "al",
            "Vol",
            "No",
        }

        # Protect decimal numbers and abbreviations
        protected_text = text
        protections = {}

        # Protect decimals
        for match in re.finditer(r"\d+\.\d+", text):
            key = f"__DECIMAL_{len(protections)}__"
            protections[key] = match.group(0)
            protected_text = protected_text.replace(match.group(0), key)

        # Protect known abbreviations
        for abbr in abbreviations:
            pattern = r"\b" + re.escape(abbr) + r"\."
            for match in re.finditer(pattern, protected_text):
                key = f"__ABBR_{len(protections)}__"
                protections[key] = match.group(0)
                protected_text = protected_text.replace(match.group(0), key)

        # Split on sentence boundaries
        # Look for period, exclamation, or question mark followed by space and capital letter
        sentence_pattern = r"(?<=[.!?])\s+(?=[A-Z])"
        sentences = re.split(sentence_pattern, protected_text)

        # Restore protected content
        restored_sentences = []
        for sentence in sentences:
            for key, value in protections.items():
                sentence = sentence.replace(key, value)
            restored_sentences.append(sentence.strip())

        # Filter out empty sentences
        return [s for s in restored_sentences if s]

    def _fix_heading_spacing(self, content: str) -> str:
        """Ensure proper spacing around headings."""
        lines = content.split("\n")
        fixed_lines = []

        for i, line in enumerate(lines):
            # Add blank line before heading if previous line is not blank
            if line.strip().startswith("#"):
                if i > 0 and fixed_lines and fixed_lines[-1].strip():
                    fixed_lines.append("")

            fixed_lines.append(line)

            # Add blank line after heading if next line is not blank and not another heading
            if line.strip().startswith("#") and i + 1 < len(lines):
                next_line = lines[i + 1]
                if next_line.strip() and not next_line.strip().startswith("#"):
                    fixed_lines.append("")

        return "\n".join(fixed_lines)

    def _normalize_blank_lines(self, content: str) -> str:
        """Remove excessive blank lines (max 2 consecutive)."""
        # Replace 3+ blank lines with 2
        content = re.sub(r"\n{4,}", "\n\n\n", content)

        # Ensure file ends with single newline
        content = content.rstrip() + "\n"

        return content


def setup_pre_commit_hook():
    """Set up the pre-commit hook (deprecated - use .pre-commit-config.yaml instead)."""
    print("WARNING: Manual hook installation is deprecated.")
    print("Please use '.pre-commit-config.yaml' to manage pre-commit hooks.")
    print("The autoformat-markdown hook has been added to .pre-commit-config.yaml")
    print("Run 'pre-commit install' to set up all hooks.")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Format markdown files with one sentence per line and fix common issues."
    )
    parser.add_argument("files", nargs="*", help="Files to format (defaults to all .md files)")
    parser.add_argument("--install-hook", action="store_true", help="Install as pre-commit hook")
    parser.add_argument(
        "--check", action="store_true", help="Check if files need formatting without modifying"
    )

    args = parser.parse_args()

    if args.install_hook:
        setup_pre_commit_hook()
        return 0

    # Get files to process
    if args.files:
        files = args.files
    else:
        # Find all markdown files
        files = []
        for root, _, filenames in os.walk("."):
            # Skip hidden directories and common exclusions
            if any(part.startswith(".") for part in root.split(os.sep)):
                continue
            if "node_modules" in root or "venv" in root or ".venv" in root:
                continue

            for filename in filenames:
                if filename.endswith(".md"):
                    files.append(os.path.join(root, filename))

    if not files:
        print("No markdown files found")
        return 0

    formatter = MarkdownFormatter()
    changed_files = []

    for filepath in files:
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            continue

        if args.check:
            # Just check, don't modify
            with open(filepath, encoding="utf-8") as f:
                original = f.read()
            formatted = formatter.format_content(original)
            if formatted != original:
                changed_files.append(filepath)
                print(f"Would format: {filepath}")
        else:
            # Actually format
            if formatter.format_file(filepath):
                changed_files.append(filepath)
                print(f"Formatted: {filepath}")

    if args.check and changed_files:
        print(f"\n{len(changed_files)} file(s) need formatting")
        return 1
    elif changed_files:
        print(f"\n✅ Formatted {len(changed_files)} file(s)")
    else:
        print("\n✅ All files already properly formatted")

    return 0


if __name__ == "__main__":
    sys.exit(main())
