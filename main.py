import numpy as np
import tensorflow as tf
import fontforge
from PIL import Image, ImageDraw, ImageFont

# Generate a small synthetic dataset of handwritten digits (0-9)
def generate_synthetic_data(num_samples=10):
    images = []
    labels = []
    for i in range(num_samples):
        digit = i % 10  # Cycle through digits 0-9
        labels.append(digit)

        # Create a blank image
        img = Image.new('L', (28, 28), color=255)  # White background
        d = ImageDraw.Draw(img)

        # Choose a font (you might need to adjust the path)
        try:
            font = ImageFont.truetype("arial.ttf", 20) # Try Arial first
        except IOError:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20) # Try DejaVu Sans if Arial fails (common in Linux)
            except IOError:
                print("Warning: Arial or DejaVu Sans font not found. Using default PIL font. The generated font may not be ideal.")
                font = ImageFont.load_default()
        # Draw the digit (adjust position for centering)
        d.text((7, 3), str(digit), fill=0, font=font)  # Black color

        # Convert to numpy array and normalize
        img_array = np.array(img) / 255.0
        images.append(img_array)

    return np.array(images), np.array(labels)

# Load the MNIST dataset (or use the synthetic data)
try:
    (x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
    x_train = x_train / 255.0
    x_test = x_test / 255.0
    num_classes = 10
except:
    print("MNIST dataset not found. Using synthetic data instead.")
    x_train, y_train = generate_synthetic_data(num_samples=100)
    x_test, y_test = generate_synthetic_data(num_samples=20)
    num_classes = 10

# Build a simple CNN model
model = tf.keras.models.Sequential([
    tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(28, 28, 1)),
    tf.keras.layers.MaxPooling2D((2, 2)),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dense(num_classes, activation='softmax')
])

model.compile(optimizer='adam',
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])

# Reshape the data for the CNN
x_train = x_train.reshape(-1, 28, 28, 1)
x_test = x_test.reshape(-1, 28, 28, 1)

# Train the model
model.fit(x_train, y_train, epochs=2)

# Evaluate the model
loss, accuracy = model.evaluate(x_test, y_test, verbose=0)
print(f"Model Accuracy: {accuracy}")

# Create a font based on the trained model
font = fontforge.font()
font.encoding = 'UnicodeFull'

# Define characters to generate (e.g., digits 0-9)
characters = [str(i) for i in range(10)]

for char in characters:
    # Generate an image of the character (using synthetic data generation)
    img = Image.new('L', (28, 28), color=255)
    d = ImageDraw.Draw(img)
    try:
        font_pil = ImageFont.truetype("arial.ttf", 20)
    except IOError:
        try:
            font_pil = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
        except IOError:
            font_pil = ImageFont.load_default()

    d.text((7, 3), char, fill=0, font=font_pil)
    img_array = np.array(img) / 255.0
    img_array = img_array.reshape(1, 28, 28, 1)

    # Predict the digit using the model (this part is not strictly necessary for font generation, but included for demonstration)
    prediction = model.predict(img_array)
    predicted_digit = np.argmax(prediction)
    print(f"Predicted digit for '{char}': {predicted_digit}")

    # Create a glyph in FontForge
    glyph = font.createChar(ord(char))

    # Resize the image to 64x64 (FontForge's default size)
    img = Image.fromarray((img_array[0,:,:,0]*255).astype(np.uint8)).resize((64, 64))
    pixels = list(img.getdata())

    # Create a bitmap representation of the glyph
    glyph.importBitmaps(pixels=[pixels], width=64, height=64, depth=8)
    glyph.width = 64

# Save the font
font.generate('handwritten_digits.ttf')
print("Font 'handwritten_digits.ttf' generated successfully.")