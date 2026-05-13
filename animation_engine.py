import json
import os

def load_mapping():
    try:
        # Looking for the file in your main root folder
        with open('animation_mapping.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"entity_specific": {}}

MAPPING_DATA = load_mapping()

def get_animation(entity, action):
    entity = entity.lower().strip()
    action = action.lower().strip()
    
    # REMOVE or COMMENT OUT the rabbit->bunny bridge to use your 'rabbit' JSON settings
    # if entity == "rabbit": entity = "bunny" 
        
    entities = MAPPING_DATA.get("entity_specific", {})
    
    if entity in entities:
        actions = entities[entity]
        mapping = actions.get(action) or actions.get("idle")
        
        if mapping:
            raw_name = mapping['animation_type']
            filename = raw_name if raw_name.endswith('.gif') else f"{raw_name}.gif"
            
            return {
                "entity": entity,
                "action": action,
                "gif": filename,
                # ADD THESE TWO LINES:
                "width": mapping.get("width", "350px"), # Pulls 450px for lion!
                "position": "50%" # Placeholder, will be set in build_scene
            }
    return None
def build_scene(detected_actions):
    animations = []
    # These are the horizontal slots (Left, Center, Right)
    positions = ["20%", "50%", "80%"]
    
    for i, (entity, action) in enumerate(detected_actions):
        # 1. Get the base data from mapping
        anim = get_animation(entity, action)
        
        if anim:
            # 2. Assign a position based on its order in the sentence
            anim['position'] = positions[i % len(positions)]
            
            # 3. Ensure a width is provided (defaults to 350px if not in JSON)
            # This matches the 'anim.width' your HTML is looking for
            anim['width'] = anim.get('width', '350px')
            
            animations.append(anim)
            
    return animations