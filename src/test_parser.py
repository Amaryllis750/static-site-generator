import unittest
from textnode import TextNode, TextType
from parser import *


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
        text_nodes)
    
    def test_bold_element_first(self):
        node = TextNode("**Daniel** is my name", TextType.TEXT)
        text_nodes = split_text_by_delimeter([node], "**", TextType.BOLD)
        self.assertListEqual([
            TextNode("", TextType.TEXT), 
            TextNode("Daniel", TextType.BOLD), 
            TextNode("is my name", TextType.TEXT)
        ], text_nodes)
        
    def test_extract_markdown_image(self):
        markdown_image = "This is my image ![image text](http://localhost:8000/images)"
        match = extract_markdown_images(markdown_image)
        self.assertListEqual([('image text', 'http://localhost:8000/images')], match)

    def test_extract_markdown_images(self):
        markdown_images = "These are some images ![image text](http://localhost:8000/images) ![some text](https://www.google.com)"
        matches = extract_markdown_images(markdown_images)
        self.assertListEqual(
            [('image text', 'http://localhost:8000/images'), ('some text', 'https://www.google.com')], 
            matches
        )
    
    def test_extract_markdown_link(self):
        markdown_link = "This is a link [some link](https://www.google.com)"
        matches = extract_markdown_links(markdown_link)
        self.assertListEqual([
            ('some link', 'https://www.google.com')
        ], matches)
    
    def test_extract_markdown_links(self):
        markdown_links = "some links are [first link](www.google.com) [second link](http://localhost:8999)"
        matches = extract_markdown_links(markdown_links)
        self.assertListEqual([
            ('first link', 'www.google.com'), 
            ('second link', 'http://localhost:8999')
        ], matches)

    def test_markdown_image_fails_for_link(self):
        markdown_link = "This is a link [some link](https://www.google.com)"
        matches = extract_markdown_images(markdown_link)
        self.assertListEqual([], matches)
        
    def test_markdown_link_fails_for_image(self):
        markdown_image =  "This is my image ![image text](http://localhost:8000/images)"
        matches = extract_markdown_links(markdown_image)
        self.assertListEqual([], matches)
        
    def test_split_image_nodes_length(self):
        textnode = TextNode("This is my image ![image text](http://localhost:8000/images) right here", TextType.TEXT)
        children_nodes=  split_image_nodes([textnode])
        self.assertEqual(3, len(children_nodes))
    
    def test_split_image_nodes(self):
        textnode = TextNode("This is my image ![image text](http://localhost:8000/images) right here", TextType.TEXT)
        children_nodes=  split_image_nodes([textnode])
        self.assertListEqual([
            TextNode("This is my image", TextType.TEXT), 
            TextNode("image text", TextType.IMAGE, "http://localhost:8000/images"), 
            TextNode("right here", TextType.TEXT)
        ], children_nodes)

    def test_split_image_nodes_multiple_elements(self):
        textnodes = [
            TextNode("This is my image ![image text](http://localhost:8000/images)", TextType.TEXT),
            TextNode("and another image", TextType.TEXT),
            TextNode("![second image](http://localhost:8000/second)", TextType.TEXT),
        ]
        children_nodes = split_image_nodes(textnodes)
        self.assertListEqual([
            TextNode("This is my image", TextType.TEXT),
            TextNode("image text", TextType.IMAGE, "http://localhost:8000/images"),
            TextNode("and another image", TextType.TEXT),
            TextNode("second image", TextType.IMAGE, "http://localhost:8000/second"),
        ], children_nodes)
        
    
    def test_split_link_nodes_length(self):
        textnode = TextNode("This is my link [link text](http://localhost:8000/links) right here", TextType.TEXT)
        children_nodes=  split_link_nodes([textnode])
        self.assertEqual(3, len(children_nodes))
        
    def test_split_link_nodes_raises_error(self):
        text_node = TextNode("This is my link [link text](http://localhost:8000/links) right here", TextType.LINK)
        with self.assertRaises(Exception):
            split_link_nodes([text_node])
        
        
    def test_split_link_nodes(self):
        text_node = TextNode("These are some links: [link text](http://localhost:800/links) rith here and [second link](some link) here", TextType.TEXT)
        children_nodes = split_link_nodes([text_node])
        self.assertListEqual([
            TextNode("These are some links:", TextType.TEXT), 
            TextNode("link text", TextType.LINK, "http://localhost:800/links"),
            TextNode("rith here and", TextType.TEXT),
            TextNode("second link", TextType.LINK, "some link"),
            TextNode("here", TextType.TEXT)
        ], children_nodes)
    