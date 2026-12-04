import unittest
from textnode import TextNode, TextType
from parser import *
import textwrap


class TestParser(unittest.TestCase):
    def test_split_text_by_delimeter(self):
        node = TextNode("This is my `code` here", TextType.TEXT)
        text_nodes = split_text_by_delimeter([node], "`", TextType.CODE)
        self.assertEqual(3, len(text_nodes))

    def test_list_elements(self):
        node = TextNode("This is my `code` here", TextType.TEXT)
        text_nodes = split_text_by_delimeter([node], "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("This is my", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode("here", TextType.TEXT),
            ],
            text_nodes,
        )

    def test_bold_element_first(self):
        node = TextNode("**Daniel** is my name", TextType.TEXT)
        text_nodes = split_text_by_delimeter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("", TextType.TEXT),
                TextNode("Daniel", TextType.BOLD),
                TextNode("is my name", TextType.TEXT),
            ],
            text_nodes,
        )

    def test_split_by_delimeter_nonexistent_element(self):
        node = TextNode("There is **no** code in this sentence", TextType.TEXT)
        text_nodes = split_text_by_delimeter([node], "`", TextType.CODE)
        self.assertEqual(1, len(text_nodes))
        self.assertEqual([node], text_nodes)

    def test_split_by_delimeter_open_delimeter(self):
        node = TextNode("There is **no code in this sentence", TextType.TEXT)
        with self.assertRaises(Exception):
            text_nodes = split_text_by_delimeter([node], "**", TextType.BOLD)

    def test_extract_markdown_image(self):
        markdown_image = "This is my image ![image text](http://localhost:8000/images)"
        match = extract_markdown_images(markdown_image)
        self.assertListEqual([("image text", "http://localhost:8000/images")], match)

    def test_extract_markdown_images(self):
        markdown_images = "These are some images ![image text](http://localhost:8000/images) ![some text](https://www.google.com)"
        matches = extract_markdown_images(markdown_images)
        self.assertListEqual(
            [
                ("image text", "http://localhost:8000/images"),
                ("some text", "https://www.google.com"),
            ],
            matches,
        )

    def test_extract_markdown_link(self):
        markdown_link = "This is a link [some link](https://www.google.com)"
        matches = extract_markdown_links(markdown_link)
        self.assertListEqual([("some link", "https://www.google.com")], matches)

    def test_extract_markdown_links(self):
        markdown_links = "some links are [first link](www.google.com) [second link](http://localhost:8999)"
        matches = extract_markdown_links(markdown_links)
        self.assertListEqual(
            [
                ("first link", "www.google.com"),
                ("second link", "http://localhost:8999"),
            ],
            matches,
        )

    def test_markdown_image_fails_for_link(self):
        markdown_link = "This is a link [some link](https://www.google.com)"
        matches = extract_markdown_images(markdown_link)
        self.assertListEqual([], matches)

    def test_markdown_link_fails_for_image(self):
        markdown_image = "This is my image ![image text](http://localhost:8000/images)"
        matches = extract_markdown_links(markdown_image)
        self.assertListEqual([], matches)

    def test_split_image_nodes_length(self):
        textnode = TextNode(
            "This is my image ![image text](http://localhost:8000/images) right here",
            TextType.TEXT,
        )
        children_nodes = split_image_nodes([textnode])
        self.assertEqual(3, len(children_nodes))

    def test_split_image_nodes(self):
        textnode = TextNode(
            "This is my image ![image text](http://localhost:8000/images) right here",
            TextType.TEXT,
        )
        children_nodes = split_image_nodes([textnode])
        self.assertListEqual(
            [
                TextNode("This is my image", TextType.TEXT),
                TextNode("image text", TextType.IMAGE, "http://localhost:8000/images"),
                TextNode("right here", TextType.TEXT),
            ],
            children_nodes,
        )

    def test_split_image_nodes_multiple_elements(self):
        textnodes = [
            TextNode(
                "This is my image ![image text](http://localhost:8000/images)",
                TextType.TEXT,
            ),
            TextNode("and another image", TextType.TEXT),
            TextNode("![second image](http://localhost:8000/second)", TextType.TEXT),
        ]
        children_nodes = split_image_nodes(textnodes)
        self.assertListEqual(
            [
                TextNode("This is my image", TextType.TEXT),
                TextNode("image text", TextType.IMAGE, "http://localhost:8000/images"),
                TextNode("and another image", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "http://localhost:8000/second"
                ),
            ],
            children_nodes,
        )

    def test_split_link_nodes_length(self):
        textnode = TextNode(
            "This is my link [link text](http://localhost:8000/links) right here",
            TextType.TEXT,
        )
        children_nodes = split_link_nodes([textnode])
        self.assertEqual(3, len(children_nodes))

    def test_split_link_nodes(self):
        text_node = TextNode(
            "These are some links: [link text](http://localhost:800/links) rith here and [second link](some link) here",
            TextType.TEXT,
        )
        children_nodes = split_link_nodes([text_node])
        self.assertListEqual(
            [
                TextNode("These are some links:", TextType.TEXT),
                TextNode("link text", TextType.LINK, "http://localhost:800/links"),
                TextNode("rith here and", TextType.TEXT),
                TextNode("second link", TextType.LINK, "some link"),
                TextNode("here", TextType.TEXT),
            ],
            children_nodes,
        )

    def test_text_to_text_nodes_plain_text(self):
        text_nodes = split_text_to_text_nodes("Just some plain text")
        self.assertListEqual(
            [TextNode("Just some plain text", TextType.TEXT)], text_nodes
        )

    def test_split_text_to_text_nodes_inline_formatting(self):
        text_nodes = split_text_to_text_nodes("This is **bold** and `code`")
        self.assertListEqual(
            [
                TextNode("This is", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode("and", TextType.TEXT),
                TextNode("code", TextType.CODE),
            ],
            text_nodes,
        )

    def test_split_text_to_text_nodes_images_and_links(self):
        text_nodes = split_text_to_text_nodes(
            "Visit [the site](https://example.com) and see ![a picture](image.png)"
        )
        self.assertListEqual(
            [
                TextNode("Visit", TextType.TEXT),
                TextNode("the site", TextType.LINK, "https://example.com"),
                TextNode("and see", TextType.TEXT),
                TextNode("a picture", TextType.IMAGE, "image.png"),
            ],
            text_nodes,
        )

    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_remove_whitespace(self):
        md = """
        This is **bolded** paragraph
        
        This is another paragraph with _italic_ text and `code` here
        This is the same paragraph on a new line
        
        - This is a list
        - with items
        
        
        """
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    
    def test_block_to_block_type_paragraph(self):
        block = "This is **bolded** over here"
        self.assertEqual(BlockType.PARAGRAPH, block_to_block_type(block))
    
    def test_block_to_block_type_list(self):
        block = "- This is a list \n- Another list here"
        self.assertEqual(BlockType.UNORDERED_LIST, block_to_block_type(block))
        
    def test_block_to_block_type_bad_list(self):
        block = "-This is a list\n with items"
        self.assertEqual(BlockType.PARAGRAPH, block_to_block_type(block))
    
    def test_block_to_block_type_code(self):
        block = """```python
        name = print(name)
        ```
        """
        self.assertEqual(BlockType.PARAGRAPH, block_to_block_type(textwrap.dedent(block)))