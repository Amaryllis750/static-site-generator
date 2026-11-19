from parser import *

textnode = TextNode("This is my image ![image text](http://localhost:8000/images) right here", TextType.TEXT)
children_nodes=  split_image_nodes([textnode])
print(children_nodes)