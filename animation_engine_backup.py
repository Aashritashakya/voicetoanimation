import pygame
import math
import json
import random
from PIL import Image, ImageDraw
import numpy as np
import os

class EntityPhysics:
    """Physics rules for different entity types"""
    
    RULES = {
        "monkey": {
            "gravity": "normal",
            "can_grab": True,
            "climb_style": "arm_over_arm",
            "limb_usage": "quadruped_biped",
            "secondary_motions": ["tail_sway", "head_bob", "arm_overreach"],
            "speed_multiplier": 0.8,
            "shadow_radius": 20
        },
        "snake": {
            "gravity": "low",
            "can_grab": False,
            "movement_type": "sine_wave",
            "body_segments": 12,
            "ground_hugging": True,
            "secondary_motions": ["tongue_flick", "scale_glitter", "head_lead"],
            "speed_multiplier": 0.6,
            "shadow_length": 100
        },
        "rabbit": {
            "gravity": "normal",
            "can_jump": True,
            "movement_type": "hop",
            "quick_movements": True,
            "secondary_motions": ["ear_flop", "nose_twitch", "tail_bob"],
            "speed_multiplier": 1.2,
            "shadow_radius": 15
        },
        "bird": {
            "gravity": "negative",  # Can fly
            "can_fly": True,
            "movement_type": "wing_flap",
            "secondary_motions": ["wing_flap", "head_turn", "tail_tilt"],
            "speed_multiplier": 1.5,
            "shadow_type": "flapping"
        },
        "generic": {
            "gravity": "normal",
            "can_grab": False,
            "movement_type": "default",
            "secondary_motions": [],
            "speed_multiplier": 1.0,
            "shadow_radius": 25
        }
    }
    
    @classmethod
    def get_rules(cls, entity_type):
        return cls.RULES.get(entity_type, cls.RULES["generic"])

class AnimationEngine:
    def __init__(self, output_dir="static/generated"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Load animation mapping
        with open('animation_mapping.json', 'r') as f:
            self.mapping = json.load(f)
        
        # Initialize pygame for rendering
        pygame.init()
        self.screen = pygame.Surface((400, 300))
        
    def extract_entity_type(self, text):
        """Extract entity type from text"""
        text_lower = text.lower()
        
        entity_keywords = {
            "monkey": ["monkey", "ape", "gorilla", "chimpanzee", "primate"],
            "snake": ["snake", "serpent", "python", "cobra", "viper", "rattlesnake"],
            "rabbit": ["rabbit", "bunny", "hare"],
            "bird": ["bird", "eagle", "sparrow", "parrot", "crow", "owl"],
            "cat": ["cat", "kitten", "feline"],
            "dog": ["dog", "puppy", "canine"],
            "horse": ["horse", "pony", "mare", "stallion"],
            "elephant": ["elephant", "pachyderm"]
        }
        
        for entity_type, keywords in entity_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return entity_type
        
        return "generic"
    
    def get_animation_spec(self, entity_type, action):
        """Get animation specification for entity + action"""
        # Try entity-specific first
        if (entity_type in self.mapping["entity_specific"] and 
            action in self.mapping["entity_specific"][entity_type]):
            return self.mapping["entity_specific"][entity_type][action]
        
        # Try synonyms
        action_synonyms = {
            "move": ["go", "travel", "proceed"],
            "run": ["sprint", "dash", "race"],
            "jump": ["leap", "bound", "hop"],
            "climb": ["scale", "ascend", "shinny"],
            "eat": ["consume", "devour", "munch"]
        }
        
        for base_action, synonyms in action_synonyms.items():
            if action in synonyms:
                if (entity_type in self.mapping["entity_specific"] and 
                    base_action in self.mapping["entity_specific"][entity_type]):
                    return self.mapping["entity_specific"][entity_type][base_action]
        
        # Fallback to generic
        if action in self.mapping["generic"]:
            return {"animation_type": self.mapping["generic"][action], "frames": 24}
        
        # Default
        return {"animation_type": "idle", "frames": 30}
    
    def generate_animation(self, entity_type, action, text=""):
        """Generate animation based on entity type and action"""
        print(f"Generating animation for: {entity_type} {action}")
        
        # Get animation specification
        anim_spec = self.get_animation_spec(entity_type, action)
        physics_rules = EntityPhysics.get_rules(entity_type)
        
        # Choose the appropriate animation method
        if entity_type == "snake" and action in ["move", "slither"]:
            frames = self.create_snake_slither(anim_spec, physics_rules)
        elif entity_type == "monkey" and action == "climb":
            frames = self.create_monkey_climb(anim_spec, physics_rules)
        elif entity_type == "rabbit" and action in ["hop", "jump"]:
            frames = self.create_rabbit_hop(anim_spec, physics_rules)
        elif entity_type == "bird" and action == "fly":
            frames = self.create_bird_fly(anim_spec, physics_rules)
        else:
            frames = self.create_generic_animation(entity_type, action, anim_spec, physics_rules)
        
        # Save as GIF
        filename = f"{entity_type}_{action}_{random.randint(0, 1000000)}.gif"
        filepath = os.path.join(self.output_dir, filename)
        
        if frames:
            frames[0].save(
                filepath,
                save_all=True,
                append_images=frames[1:],
                duration=anim_spec.get("frame_time", 0.1) * 1000,
                loop=0,
                optimize=True
            )
            print(f"Animation saved: {filepath}")
            return filepath
        
        return None
    
    def create_snake_slither(self, anim_spec, physics_rules):
        """Create snake slithering animation"""
        frames = []
        num_frames = anim_spec.get("frames", 30)
        segments = physics_rules.get("body_segments", 12)
        
        for frame_num in range(num_frames):
            # Create a new image
            img = Image.new('RGBA', (300, 200), (135, 206, 235, 0))  # Transparent sky blue
            draw = ImageDraw.Draw(img)
            
            # Base position
            base_y = 100
            
            # Draw snake body with sine wave
            for i in range(segments):
                # Calculate wave
                wave_offset = math.sin(frame_num * 0.2 + i * 0.3) * 8
                
                # Calculate segment position
                x = 50 + i * 15
                y = base_y + wave_offset
                
                # Taper width toward tail
                width = 12 - (i * 0.7)
                height = 8
                
                # Draw segment
                color = (0, 100 + i * 3, 0, 255)  # Green gradient
                draw.ellipse([x, y, x + width, y + height], fill=color)
                
                # Add scale pattern
                if i % 2 == 0:
                    scale_color = (0, 150 + i * 2, 0, 255)
                    scale_x = x + width / 2 - 2
                    scale_y = y + height / 2 - 2
                    draw.ellipse([scale_x, scale_y, scale_x + 4, scale_y + 4], fill=scale_color)
            
            # Draw head
            head_x = 50
            head_y = base_y + math.sin(frame_num * 0.2) * 8
            draw.ellipse([head_x - 10, head_y - 5, head_x + 10, head_y + 10], fill=(0, 80, 0, 255))
            
            # Draw eyes
            draw.ellipse([head_x - 5, head_y, head_x - 2, head_y + 3], fill=(255, 255, 255, 255))
            draw.ellipse([head_x - 4, head_y + 1, head_x - 3, head_y + 2], fill=(0, 0, 0, 255))
            
            # Add tongue flick every few frames
            if frame_num % 10 < 3:  # Tongue out for 3 frames
                tongue_length = 8 + math.sin(frame_num) * 3
                draw.line([head_x + 10, head_y + 3, head_x + 10 + tongue_length, head_y], 
                         fill=(255, 0, 0, 255), width=2)
            
            # Add elongated shadow
            shadow_y = head_y + 20
            for i in range(segments):
                shadow_x = 52 + i * 15
                shadow_width = 10 - (i * 0.6)
                draw.ellipse([shadow_x, shadow_y, shadow_x + shadow_width, shadow_y + 5], 
                            fill=(0, 0, 0, 50))
            
            frames.append(img)
        
        return frames
    
    def create_monkey_climb(self, anim_spec, physics_rules):
        """Create monkey climbing animation"""
        frames = []
        num_frames = anim_spec.get("frames", 24)
        
        for frame_num in range(num_frames):
            img = Image.new('RGBA', (300, 300), (135, 206, 235, 0))
            draw = ImageDraw.Draw(img)
            
            # Base position (monkey climbs upward)
            base_x = 150
            base_y = 150 - (frame_num * 2)  # Moving upward
            
            # Draw body (brown)
            body_color = (139, 69, 19, 255)
            draw.ellipse([base_x - 15, base_y, base_x + 15, base_y + 40], fill=body_color)
            
            # Draw head
            draw.ellipse([base_x - 12, base_y - 20, base_x + 12, base_y], fill=body_color)
            
            # Draw arms (longer than usual)
            arm_angle = math.sin(frame_num * 0.3) * 0.5  # Arm swing
            
            # Left arm (reaching up)
            left_arm_length = 25
            left_arm_end_x = base_x - 30 + math.sin(frame_num * 0.5) * 5
            left_arm_end_y = base_y - 10 + math.sin(frame_num * 0.3) * 8
            draw.line([base_x - 10, base_y + 10, left_arm_end_x, left_arm_end_y], 
                     fill=body_color, width=6)
            
            # Right arm (pulling up)
            right_arm_length = 20
            right_arm_end_x = base_x + 20 + math.sin(frame_num * 0.5 + 1.5) * 5
            right_arm_end_y = base_y + 5 + math.sin(frame_num * 0.3 + 1.5) * 8
            draw.line([base_x + 10, base_y + 10, right_arm_end_x, right_arm_end_y], 
                     fill=body_color, width=6)
            
            # Draw legs
            leg_swing = math.sin(frame_num * 0.4) * 10
            draw.line([base_x - 8, base_y + 40, base_x - 15, base_y + 60 + leg_swing], 
                     fill=body_color, width=5)
            draw.line([base_x + 8, base_y + 40, base_x + 15, base_y + 60 - leg_swing], 
                     fill=body_color, width=5)
            
            # Draw tail (monkey tail sways)
            tail_angle = math.sin(frame_num * 0.2) * 30
            tail_length = 40
            tail_end_x = base_x + math.cos(math.radians(tail_angle)) * tail_length
            tail_end_y = base_y + 30 + math.sin(math.radians(tail_angle)) * tail_length / 2
            draw.line([base_x, base_y + 30, tail_end_x, tail_end_y], 
                     fill=body_color, width=4)
            
            # Draw face
            draw.ellipse([base_x - 8, base_y - 15, base_x - 4, base_y - 11], fill=(255, 255, 255, 255))
            draw.ellipse([base_x + 4, base_y - 15, base_x + 8, base_y - 11], fill=(255, 255, 255, 255))
            draw.ellipse([base_x - 7, base_y - 14, base_x - 5, base_y - 12], fill=(0, 0, 0, 255))
            draw.ellipse([base_x + 5, base_y - 14, base_x + 7, base_y - 12], fill=(0, 0, 0, 255))
            
            # Draw round shadow
            shadow_y = base_y + 60
            draw.ellipse([base_x - 20, shadow_y, base_x + 20, shadow_y + 10], 
                        fill=(0, 0, 0, 50))
            
            # Add tree/branches for context
            draw.rectangle([130, 50, 135, 250], fill=(101, 67, 33, 255))
            draw.ellipse([120, 140, 145, 160], fill=(34, 139, 34, 200))
            
            frames.append(img)
        
        return frames
    
    def create_rabbit_hop(self, anim_spec, physics_rules):
        """Create rabbit hopping animation"""
        frames = []
        num_frames = anim_spec.get("frames", 10)
        
        for frame_num in range(num_frames):
            img = Image.new('RGBA', (300, 200), (135, 206, 235, 0))
            draw = ImageDraw.Draw(img)
            
            # Hop motion (bounce)
            hop_height = 8
            y_offset = abs(math.sin(frame_num * 0.5)) * hop_height
            
            base_x = 150 + frame_num * 10  # Moving right
            base_y = 120 - y_offset
            
            # Draw body (white/gray)
            body_color = (220, 220, 220, 255)
            draw.ellipse([base_x - 15, base_y, base_x + 15, base_y + 30], fill=body_color)
            
            # Draw head
            draw.ellipse([base_x - 10, base_y - 15, base_x + 10, base_y], fill=body_color)
            
            # Draw ears (rabbit has long ears)
            ear_flop = math.sin(frame_num * 0.8) * 5
            draw.ellipse([base_x - 8, base_y - 25, base_x - 3, base_y - 10 + ear_flop], 
                        fill=body_color)
            draw.ellipse([base_x + 3, base_y - 25, base_x + 8, base_y - 10 - ear_flop], 
                        fill=body_color)
            
            # Draw legs in hopping position
            if frame_num % num_frames < num_frames / 2:
                # Front legs together, back legs extended
                draw.line([base_x - 5, base_y + 30, base_x - 5, base_y + 50], 
                         fill=body_color, width=4)
                draw.line([base_x + 5, base_y + 30, base_x + 5, base_y + 50], 
                         fill=body_color, width=4)
                # Back legs
                draw.line([base_x - 10, base_y + 25, base_x - 20, base_y + 45], 
                         fill=body_color, width=5)
                draw.line([base_x + 10, base_y + 25, base_x + 20, base_y + 45], 
                         fill=body_color, width=5)
            else:
                # All legs gathered for hop
                draw.line([base_x - 5, base_y + 30, base_x - 10, base_y + 40], 
                         fill=body_color, width=4)
                draw.line([base_x + 5, base_y + 30, base_x + 10, base_y + 40], 
                         fill=body_color, width=4)
            
            # Draw face
            draw.ellipse([base_x - 5, base_y - 10, base_x - 2, base_y - 7], 
                        fill=(255, 255, 255, 255))
            draw.ellipse([base_x + 2, base_y - 10, base_x + 5, base_y - 7], 
                        fill=(255, 255, 255, 255))
            draw.ellipse([base_x - 4, base_y - 9, base_x - 3, base_y - 8], 
                        fill=(0, 0, 0, 255))
            draw.ellipse([base_x + 3, base_y - 9, base_x + 4, base_y - 8], 
                        fill=(0, 0, 0, 255))
            
            # Nose twitch
            nose_wiggle = math.sin(frame_num * 2) * 2
            draw.ellipse([base_x - 2 + nose_wiggle, base_y - 5, base_x + 2 + nose_wiggle, base_y - 3], 
                        fill=(255, 150, 150, 255))
            
            # Draw small round shadow
            shadow_y = base_y + 50
            draw.ellipse([base_x - 15, shadow_y, base_x + 15, shadow_y + 8], 
                        fill=(0, 0, 0, 50))
            
            frames.append(img)
        
        return frames
    
    def create_bird_fly(self, anim_spec, physics_rules):
        """Create bird flying animation"""
        frames = []
        num_frames = anim_spec.get("frames", 6)
        
        for frame_num in range(num_frames):
            img = Image.new('RGBA', (400, 300), (135, 206, 235, 0))
            draw = ImageDraw.Draw(img)
            
            # Bird position (moving across screen)
            base_x = 50 + frame_num * 20
            base_y = 100 + math.sin(frame_num) * 10  # Gentle up/down
            
            # Wing flapping
            wing_angle = math.sin(frame_num * 2) * 30
            
            # Draw body
            body_color = (100, 100, 100, 255)  # Gray bird
            draw.ellipse([base_x - 10, base_y - 5, base_x + 10, base_y + 15], fill=body_color)
            
            # Draw head
            draw.ellipse([base_x + 5, base_y - 10, base_x + 15, base_y], fill=body_color)
            
            # Draw wings
            wing_color = (80, 80, 80, 255)
            
            # Left wing
            left_wing_points = [
                (base_x - 5, base_y),
                (base_x - 30, base_y - 20 + math.sin(wing_angle) * 10),
                (base_x - 10, base_y + 5)
            ]
            draw.polygon(left_wing_points, fill=wing_color)
            
            # Right wing
            right_wing_points = [
                (base_x + 5, base_y),
                (base_x + 30, base_y - 20 - math.sin(wing_angle) * 10),
                (base_x + 10, base_y + 5)
            ]
            draw.polygon(right_wing_points, fill=wing_color)
            
            # Draw tail
            tail_tilt = math.sin(frame_num * 0.5) * 10
            draw.polygon([
                (base_x, base_y + 15),
                (base_x - 10 + tail_tilt, base_y + 30),
                (base_x + 10 + tail_tilt, base_y + 30)
            ], fill=wing_color)
            
            # Draw beak
            draw.polygon([
                (base_x + 15, base_y - 5),
                (base_x + 25, base_y - 5),
                (base_x + 15, base_y + 2)
            ], fill=(255, 200, 0, 255))
            
            # Draw eye
            draw.ellipse([base_x + 10, base_y - 8, base_x + 13, base_y - 5], 
                        fill=(255, 255, 255, 255))
            draw.ellipse([base_x + 11, base_y - 7, base_x + 12, base_y - 6], 
                        fill=(0, 0, 0, 255))
            
            # Draw flapping shadow (changes with wing position)
            shadow_y = base_y + 40
            shadow_width = 40 + abs(math.sin(wing_angle)) * 10
            draw.ellipse([base_x - shadow_width/2, shadow_y, 
                         base_x + shadow_width/2, shadow_y + 8], 
                        fill=(0, 0, 0, 30))
            
            frames.append(img)
        
        return frames
    
    def create_generic_animation(self, entity_type, action, anim_spec, physics_rules):
        """Create generic animation as fallback"""
        frames = []
        num_frames = anim_spec.get("frames", 24)
        
        for frame_num in range(num_frames):
            img = Image.new('RGBA', (300, 200), (135, 206, 235, 0))
            draw = ImageDraw.Draw(img)
            
            # Simple moving circle based on action
            base_x = 150
            base_y = 100
            
            if action in ["run", "move"]:
                base_x = 100 + (frame_num * 5) % 200
                base_y = 100 + math.sin(frame_num * 0.3) * 5
            elif action == "jump":
                base_y = 100 - abs(math.sin(frame_num * 0.2)) * 30
            elif action == "climb":
                base_y = 150 - (frame_num * 2)
            
            # Draw simple character
            color = (128, 128, 128, 255)  # Gray for generic
            draw.ellipse([base_x - 15, base_y - 15, base_x + 15, base_y + 15], fill=color)
            
            # Simple shadow
            draw.ellipse([base_x - 20, base_y + 20, base_x + 20, base_y + 25], 
                        fill=(0, 0, 0, 50))
            
            frames.append(img)
        
        return frames

# Singleton instance
animation_engine = AnimationEngine()

def generate_animation_from_text(text, action=""):
    """Main function to generate animation from text"""
    engine = AnimationEngine()
    
    # Extract entity type
    entity_type = engine.extract_entity_type(text)
    
    # If no action provided, try to extract from text
    if not action:
        # Simple action extraction (you should use your NLP for this)
        if "climb" in text.lower():
            action = "climb"
        elif "run" in text.lower() or "move" in text.lower():
            action = "move"
        elif "jump" in text.lower() or "hop" in text.lower():
            action = "jump"
        elif "fly" in text.lower():
            action = "fly"
        else:
            action = "idle"
    
    # Generate animation
    return engine.generate_animation(entity_type, action, text)

# Test function
def test_animations():
    """Test all entity animations"""
    test_cases = [
        ("monkey", "climb", "A monkey climbs a tree"),
        ("snake", "move", "The snake slithers on the ground"),
        ("rabbit", "hop", "The rabbit hops quickly"),
        ("bird", "fly", "A bird flies in the sky"),
    ]
    
    for entity_type, action, text in test_cases:
        print(f"\nTesting: {entity_type} - {action}")
        result = generate_animation_from_text(text, action)
        if result:
            print(f"✓ Generated: {result}")
        else:
            print("✗ Failed to generate")

if __name__ == "__main__":
    print("Animation Engine - Testing Entity-Specific Animations")
    print("=" * 50)
    test_animations()