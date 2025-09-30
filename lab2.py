from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS

g = Graph()
EX = Namespace("http://example.org/ontology#")

is_a = RDF.type
part_of = EX.part_of
eats = EX.eats

animal = EX.Animal
g.add((animal, is_a, RDFS.Class))

mammal = EX.Mammal
bird = EX.Bird
fish = EX.Fish
insect = EX.Insect
reptile = EX.Reptile
g.add((mammal, RDFS.subClassOf, animal))
g.add((bird, RDFS.subClassOf, animal))
g.add((fish, RDFS.subClassOf, animal))
g.add((insect, RDFS.subClassOf, animal))
g.add((reptile, RDFS.subClassOf, animal))

predator = EX.Predator
herbivore = EX.Herbivore
omnivore = EX.Omnivore
g.add((predator, RDFS.subClassOf, mammal))
g.add((herbivore, RDFS.subClassOf, mammal))
g.add((omnivore, RDFS.subClassOf, mammal))

dog = EX.Dog
cat = EX.Cat
lion = EX.Lion
cow = EX.Cow
bear = EX.Bear
eagle = EX.Eagle
shark = EX.Shark
g.add((dog, RDFS.subClassOf, predator))
g.add((cat, RDFS.subClassOf, predator))
g.add((lion, RDFS.subClassOf, predator))
g.add((cow, RDFS.subClassOf, herbivore))
g.add((bear, RDFS.subClassOf, omnivore)) # Animal -> Mammal -> Omnivore -> Bear
g.add((eagle, RDFS.subClassOf, bird))
g.add((shark, RDFS.subClassOf, fish))

head = EX.Head
body = EX.Body
paw = EX.Paw
wing = EX.Wing
tail = EX.Tail
fur = EX.Fur
feather = EX.Feather
fin = EX.Fin
scale = EX.Scale
claw = EX.Claw

# Dog instances
rex = EX.Rex
buddy = EX.Buddy
g.add((rex, is_a, dog))
g.add((buddy, is_a, dog))

# Cat instances
whiskers = EX.Whiskers
smokey = EX.Smokey
g.add((whiskers, is_a, cat))
g.add((smokey, is_a, cat))

# Lion instances
simba = EX.Simba
mufasa = EX.Mufasa
g.add((simba, is_a, lion))
g.add((mufasa, is_a, lion))

# Cow instances
bessie = EX.Bessie
daisy = EX.Daisy
g.add((bessie, is_a, cow))
g.add((daisy, is_a, cow))

# Bear instances
baloo = EX.Baloo
yogi = EX.Yogi
g.add((baloo, is_a, bear))
g.add((yogi, is_a, bear))

# Eagle instances
sky = EX.Sky
hunter = EX.Hunter
g.add((sky, is_a, eagle))
g.add((hunter, is_a, eagle))

# Shark instances
jaws = EX.Jaws
bruce = EX.Bruce
g.add((jaws, is_a, shark))
g.add((bruce, is_a, shark))

# Dog parts
g.add((paw, part_of, dog))
g.add((tail, part_of, dog))
g.add((head, part_of, dog))
g.add((fur, part_of, tail)) # Fur is part_of tail

# Cat parts
g.add((paw, part_of, cat))
g.add((tail, part_of, cat))
g.add((fur, part_of, cat))
g.add((claw, part_of, paw)) # Claw is part_of paw

# Eagle parts
g.add((wing, part_of, eagle))
g.add((feather, part_of, wing)) # Feather is part_of wing

# Shark parts
g.add((fin, part_of, shark))
g.add((scale, part_of, shark))

# Eating habits
g.add((lion, eats, cow))
g.add((cat, eats, fish))
g.add((bear, eats, fish))
g.add((eagle, eats, fish))


def find_path(graph, start_node, end_node, path=[]):
    """
    A recursive function to find a path between two nodes in the graph using Depth-First Search.
    """
    path = path + [start_node]
    if start_node == end_node:
        return path
    
    for s, p, o in graph.triples((start_node, None, None)):
        if o not in path:
            new_path = find_path(graph, o, end_node, path)
            if new_path:
                return new_path
    return None

def are_related(graph, start_term, end_term):
    """
    Checks if two terms are related by searching for a path between them in the graph.
    It checks for paths in both forward and reverse directions.
    """
    try:
        start_node = EX[start_term]
        end_node = EX[end_term]
    except KeyError:
        print(f"Error: One or both concepts ('{start_term}', '{end_term}') do not exist in the knowledge base.")
        return

    # Search for a path in the forward direction (e.g., Dog -> Tail -> Fur)
    forward_path = find_path(graph, start_node, end_node)
    if forward_path:
        print(f"Yes, '{start_term}' is related to '{end_term}'. Path found:")
        print(" -> ".join([node.split('#')[-1] for node in forward_path]))
        return

    # if no direct path, search in the reverse direction (e.g., Fur -> Tail -> Dog), by temporarily creating a graph with reversed relationships.
    reverse_graph = Graph()
    for s, p, o in graph:
        reverse_graph.add((o, p, s))
    
    reverse_path = find_path(reverse_graph, start_node, end_node)
    if reverse_path:
        print(f"Yes, '{start_term}' is related to '{end_term}'. Path found:")
        # Print the reversed path in a logical order
        print(" -> ".join([node.split('#')[-1] for node in reversed(reverse_path)]))
        return

    print(f"No, a direct relationship between '{start_term}' and '{end_term}' was not found.")


def main_loop():
    print("--- INTERACTIVE KNOWLEDGE BASE ---")
    
    concepts = set()
    for s, p, o in g:
        if str(s).startswith(EX):
            concepts.add(str(s).split('#')[-1])
        if isinstance(o, URIRef) and str(o).startswith(EX):
            concepts.add(str(o).split('#')[-1])
            
    print("Available concepts:", ", ".join(sorted(list(concepts))))
    print("\nInstructions:")
    print("Enter two concepts separated by a space to check if they are related (e.g., 'Dog Fur').")
    print("Enter 'quit' to exit the program.")
    
    while True:
        user_input = input("\nEnter your query: ").strip()

        if user_input.lower() == 'quit':
            print("Exiting...")
            break

        terms = user_input.split()
        if len(terms) != 2:
            print("Invalid format. Please enter exactly two concepts separated by a space.")
            continue
        
        start_term = terms[0].capitalize()
        end_term = terms[1].capitalize()
        
        are_related(g, start_term, end_term)

if __name__ == "__main__":
    main_loop()