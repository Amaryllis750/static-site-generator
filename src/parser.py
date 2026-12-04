from textnode import TextNode, TextType
import re
import textwrap
from enum import Enum

class BlockType(Enum):
    PARAGRAPH = "PARAGRAPH"
    HEADING="HEADING"
    MULTILINE_CODE="MULTILINE_CODE"
    QUOTE="QUOTE"
    UNORDERED_LIST="UNORDERED_LIST"
    ORDERED_LIST="ORDERED_LIST"


def split_text_by_delimeter(
    nodes: list[TextNode], delimeter: str, text_type: TextType
) -> list[TextNode]:
    node_units = []
    for node in nodes:
        if node.text_type is not TextType.TEXT:
            node_units.append(node)
            continue

        elements = node.value.split(delimeter)
        if len(elements) % 2 == 0:
            # if the delimeter was not closed, the length of the list will be even
            raise Exception(f"Delimeter f{delimeter} was not closed")
        sub_nodes = [
            TextNode(x.strip(), TextType.TEXT) if i % 2 == 0 else TextNode(x.strip(), text_type)
            for i, x in enumerate(elements)
        ]   
        node_units.extend(sub_nodes)

    return node_units

def extract_markdown_images(text: str)-> list[tuple[str, str]]:
    matches = list(re.findall(r"\!\[(.*?)\]\((.*?)\)", text))
    return matches if len(matches) > 0 else []

def extract_markdown_links(text: str) -> list   [tuple[str, str]]:
    matches = list(re.findall(r"(?<!!)\[(.*?)]\((.*?)\)", text))
    return matches if len(matches) > 0 else []

def split_image_nodes(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        matches = extract_markdown_images(node.value)
        text_index = 0
        for match in matches:
            """ For each match, we'd get the text before it and the match"""
            reconstructed_image = f"![{match[0]}]({match[1]})"
            image_start_index = node.value.find(reconstructed_image)
            extracted_text = node.value[text_index:image_start_index]
            if extracted_text:
                new_nodes.append(TextNode(extracted_text.strip(), TextType.TEXT))
            new_nodes.append(TextNode(match[0].strip(), TextType.IMAGE, match[1].strip()))
            text_index = image_start_index + len(reconstructed_image)
        
        # check if there is any text after it
        remaining_text = node.value[text_index:]
        if remaining_text:
            new_nodes.append(TextNode(remaining_text.strip(), TextType.TEXT))
    
    return new_nodes

def split_link_nodes(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        matches = extract_markdown_links(node.value)
        text_index = 0
        for match in matches:
            link_string = f"[{match[0]}]({match[1]})"
            match_start_index = node.value.find(link_string)
            preceeding_text = node.value[text_index:match_start_index]
            if preceeding_text.strip():
                new_nodes.append(TextNode(preceeding_text.strip(), TextType.TEXT))
            # append the link
            new_nodes.append(TextNode(match[0].strip(), TextType.LINK, match[1].strip()))
            text_index = match_start_index + len(link_string)
            
        
        remaining_text = node.value[text_index:]
        if remaining_text.strip():
            new_nodes.append(TextNode(remaining_text.strip(), TextType.TEXT))
    
    return new_nodes
            
    
def split_text_to_text_nodes(text: str) -> list[TextNode]:
    node = TextNode(text, TextType.TEXT)
    split_by_code = split_text_by_delimeter([node], '`', TextType.CODE)
    split_by_bold = split_text_by_delimeter(split_by_code, '**', TextType.BOLD)
    split_by_italic = split_text_by_delimeter(split_by_bold, '*', TextType.ITALIC)
    split_by_images = split_image_nodes(split_by_italic)
    split_by_links = split_link_nodes(split_by_images)
    return split_by_links

def markdown_to_blocks(text: str) -> list[str]:
    text = textwrap.dedent(text).strip()
    blocks = text.split("\n\n")
    blocks = [block.strip() for block in blocks] # remove whitespace
    blocks = [block for block in blocks if block] # remove empty blocks
    return blocks

def block_to_block_type(block: str) -> BlockType:
    heading_regex = r"^(#{1,6})[ \t]+(.+)\Z"
    multiline_code_regex = r"(?m)^```[^\n]*\n([\s\S]*?)\n```[ \t]*$"
    quote_regex = r"^>[ \t]?(.*)\Z"
    unordered_list_regex = r"\A-[ \t]+.+(?:\n-[ \t]+.+)*\Z"
    ordered_list_regex = r"\A\d+\.[ \t]+.+(?:\n\d+\.[ \t]+.+)*\Z"
    
    if re.fullmatch(heading_regex, block):
        return BlockType.HEADING
    elif re.fullmatch(multiline_code_regex, block):
        return BlockType.MULTILINE_CODE
    elif re.fullmatch(quote_regex, block):
        return BlockType.QUOTE
    elif re.fullmatch(unordered_list_regex, block):
        return BlockType.UNORDERED_LIST
    elif re.fullmatch(ordered_list_regex, block):
        return BlockType.ORDERED_LIST
    else:
        return BlockType.PARAGRAPH