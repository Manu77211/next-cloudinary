#!/usr/bin/env python3
"""
Cloudinary Image Uploader for Code A2Z Blog Platform

This script provides a command-line interface for uploading and managing images
on Cloudinary, optimized for blog content creation and management.

Features:
    - Upload single or multiple images
    - Apply transformations (resize, crop, effects)
    - Generate optimized URLs for different formats
    - Background removal
    - Create social media cards
    - Batch processing for blog assets

Usage:
    python cloudinary_image_uploader.py upload image.jpg
    python cloudinary_image_uploader.py transform image.jpg --width 800 --height 600
    python cloudinary_image_uploader.py social-card "Your Title" --output og-image.jpg

Dependencies:
    pip install cloudinary

Environment Variables Required:
    CLOUDINARY_CLOUD_NAME
    CLOUDINARY_API_KEY
    CLOUDINARY_API_SECRET
"""

import os
import sys
import argparse
import cloudinary
import cloudinary.uploader
import cloudinary.api
import cloudinary.utils
from urllib.parse import urlparse
import requests
from PIL import Image
import io

class CloudinaryImageManager:
    def __init__(self):
        # Configure Cloudinary
        cloudinary.config(
            cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME'),
            api_key=os.getenv('CLOUDINARY_API_KEY'),
            api_secret=os.getenv('CLOUDINARY_API_SECRET')
        )

        if not all([os.getenv('CLOUDINARY_CLOUD_NAME'),
                   os.getenv('CLOUDINARY_API_KEY'),
                   os.getenv('CLOUDINARY_API_SECRET')]):
            print("Error: Missing Cloudinary credentials. Set environment variables:")
            print("  CLOUDINARY_CLOUD_NAME")
            print("  CLOUDINARY_API_KEY")
            print("  CLOUDINARY_API_SECRET")
            sys.exit(1)

    def upload_image(self, file_path, folder="blog-images", public_id=None, **transformations):
        """
        Upload an image to Cloudinary with optional transformations.

        Args:
            file_path (str): Path to the image file
            folder (str): Cloudinary folder to upload to
            public_id (str): Custom public ID for the image
            **transformations: Additional transformation parameters

        Returns:
            dict: Upload result with URLs and metadata
        """
        try:
            if not os.path.exists(file_path):
                print(f"Error: File '{file_path}' not found.")
                return None

            # Prepare upload options
            upload_options = {
                'folder': folder,
                'resource_type': 'image'
            }

            if public_id:
                upload_options['public_id'] = public_id

            # Add transformations if provided
            if transformations:
                upload_options['transformation'] = transformations

            # Upload the image
            result = cloudinary.uploader.upload(file_path, **upload_options)

            print(f"✅ Successfully uploaded: {file_path}")
            print(f"   Public ID: {result['public_id']}")
            print(f"   URL: {result['secure_url']}")
            print(f"   Size: {result['bytes']} bytes")

            return result

        except Exception as e:
            print(f"❌ Upload failed: {str(e)}")
            return None

    def apply_transformation(self, public_id, **transformations):
        """
        Apply transformations to an existing image and get the transformed URL.

        Args:
            public_id (str): Public ID of the image
            **transformations: Transformation parameters

        Returns:
            str: Transformed image URL
        """
        try:
            url, options = cloudinary.utils.cloudinary_url(public_id, **transformations)
            print(f"🔄 Transformed URL: {url}")
            return url
        except Exception as e:
            print(f"❌ Transformation failed: {str(e)}")
            return None

    def remove_background(self, public_id):
        """
        Remove background from an image using Cloudinary's AI.

        Args:
            public_id (str): Public ID of the image

        Returns:
            str: URL of the image with background removed
        """
        try:
            url = self.apply_transformation(public_id, effect="remove_background")
            print("🎨 Background removed successfully")
            return url
        except Exception as e:
            print(f"❌ Background removal failed: {str(e)}")
            return None

    def create_social_card(self, text, width=1200, height=630, background_color="f0f0f0",
                          text_color="000000", font_size=60, public_id=None):
        """
        Create a social media card (Open Graph image) with text overlay.

        Args:
            text (str): Text to display on the card
            width (int): Card width
            height (int): Card height
            background_color (str): Background color (hex without #)
            text_color (str): Text color (hex without #)
            font_size (int): Font size
            public_id (str): Optional public ID for the generated image

        Returns:
            str: URL of the generated social card
        """
        try:
            # Create a base image with background color
            base_transform = {
                'width': width,
                'height': height,
                'background': background_color,
                'crop': 'fill'
            }

            # Add text overlay
            text_overlay = f"text:Arial_{font_size}_bold:{text},co_rgb:{text_color},g_center"

            transformations = {
                **base_transform,
                'overlay': text_overlay,
                'gravity': 'center'
            }

            if public_id:
                transformations['public_id'] = public_id

            url, options = cloudinary.utils.cloudinary_url("blank", **transformations)
            print(f"📱 Social card created: {url}")
            return url

        except Exception as e:
            print(f"❌ Social card creation failed: {str(e)}")
            return None

    def optimize_for_web(self, public_id, format='auto', quality='auto'):
        """
        Get an optimized URL for web delivery.

        Args:
            public_id (str): Public ID of the image
            format (str): Image format (auto, webp, avif, etc.)
            quality (str): Quality setting (auto, best, good, etc.)

        Returns:
            str: Optimized image URL
        """
        try:
            url = self.apply_transformation(
                public_id,
                fetch_format=format,
                quality=quality,
                dpr='auto'
            )
            print("⚡ Optimized for web delivery")
            return url
        except Exception as e:
            print(f"❌ Optimization failed: {str(e)}")
            return None

    def batch_upload(self, file_paths, folder="blog-images"):
        """
        Upload multiple images in batch.

        Args:
            file_paths (list): List of file paths to upload
            folder (str): Cloudinary folder

        Returns:
            list: List of upload results
        """
        results = []
        print(f"📦 Starting batch upload of {len(file_paths)} images...")

        for i, file_path in enumerate(file_paths, 1):
            print(f"\n[{i}/{len(file_paths)}] Uploading: {os.path.basename(file_path)}")
            result = self.upload_image(file_path, folder)
            if result:
                results.append(result)

        print(f"\n✅ Batch upload complete: {len(results)}/{len(file_paths)} successful")
        return results

    def get_image_info(self, public_id):
        """
        Get detailed information about an uploaded image.

        Args:
            public_id (str): Public ID of the image

        Returns:
            dict: Image metadata
        """
        try:
            result = cloudinary.api.resource(public_id)
            print(f"📊 Image Info for: {public_id}")
            print(f"   Format: {result['format']}")
            print(f"   Dimensions: {result['width']}x{result['height']}")
            print(f"   Size: {result['bytes']} bytes")
            print(f"   Created: {result['created_at']}")
            return result
        except Exception as e:
            print(f"❌ Failed to get image info: {str(e)}")
            return None

def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="Cloudinary Image Manager for Blog Platforms",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Upload a single image
  python cloudinary_image_uploader.py upload image.jpg

  # Upload with transformations
  python cloudinary_image_uploader.py upload image.jpg --width 800 --height 600 --crop fill

  # Apply transformation to existing image
  python cloudinary_image_uploader.py transform my-image --width 400 --effect blur:300

  # Remove background
  python cloudinary_image_uploader.py remove-bg my-image

  # Create social media card
  python cloudinary_image_uploader.py social-card "My Blog Title" --output og-image

  # Get image information
  python cloudinary_image_uploader.py info my-image

  # Batch upload multiple images
  python cloudinary_image_uploader.py batch image1.jpg image2.jpg image3.jpg
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Upload command
    upload_parser = subparsers.add_parser('upload', help='Upload an image')
    upload_parser.add_argument('file', help='Image file to upload')
    upload_parser.add_argument('--folder', default='blog-images', help='Cloudinary folder')
    upload_parser.add_argument('--public-id', help='Custom public ID')
    upload_parser.add_argument('--width', type=int, help='Resize width')
    upload_parser.add_argument('--height', type=int, help='Resize height')
    upload_parser.add_argument('--crop', choices=['fill', 'fit', 'scale', 'crop'], help='Crop mode')
    upload_parser.add_argument('--effect', help='Apply effect (e.g., blur:300, grayscale)')

    # Transform command
    transform_parser = subparsers.add_parser('transform', help='Apply transformation to existing image')
    transform_parser.add_argument('public_id', help='Public ID of the image')
    transform_parser.add_argument('--width', type=int, help='Resize width')
    transform_parser.add_argument('--height', type=int, help='Resize height')
    transform_parser.add_argument('--crop', choices=['fill', 'fit', 'scale', 'crop'], help='Crop mode')
    transform_parser.add_argument('--effect', help='Apply effect')
    transform_parser.add_argument('--quality', default='auto', help='Quality setting')

    # Remove background command
    remove_bg_parser = subparsers.add_parser('remove-bg', help='Remove background from image')
    remove_bg_parser.add_argument('public_id', help='Public ID of the image')

    # Social card command
    social_parser = subparsers.add_parser('social-card', help='Create social media card')
    social_parser.add_argument('text', help='Text for the card')
    social_parser.add_argument('--width', type=int, default=1200, help='Card width')
    social_parser.add_argument('--height', type=int, default=630, help='Card height')
    social_parser.add_argument('--bg-color', default='f0f0f0', help='Background color (hex)')
    social_parser.add_argument('--text-color', default='000000', help='Text color (hex)')
    social_parser.add_argument('--font-size', type=int, default=60, help='Font size')
    social_parser.add_argument('--output', help='Save as file (optional)')

    # Info command
    info_parser = subparsers.add_parser('info', help='Get image information')
    info_parser.add_argument('public_id', help='Public ID of the image')

    # Batch upload command
    batch_parser = subparsers.add_parser('batch', help='Batch upload multiple images')
    batch_parser.add_argument('files', nargs='+', help='Image files to upload')
    batch_parser.add_argument('--folder', default='blog-images', help='Cloudinary folder')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    manager = CloudinaryImageManager()

    try:
        if args.command == 'upload':
            transformations = {}
            if args.width:
                transformations['width'] = args.width
            if args.height:
                transformations['height'] = args.height
            if args.crop:
                transformations['crop'] = args.crop
            if args.effect:
                transformations['effect'] = args.effect

            manager.upload_image(args.file, args.folder, args.public_id, **transformations)

        elif args.command == 'transform':
            transformations = {}
            if args.width:
                transformations['width'] = args.width
            if args.height:
                transformations['height'] = args.height
            if args.crop:
                transformations['crop'] = args.crop
            if args.effect:
                transformations['effect'] = args.effect
            if args.quality:
                transformations['quality'] = args.quality

            manager.apply_transformation(args.public_id, **transformations)

        elif args.command == 'remove-bg':
            manager.remove_background(args.public_id)

        elif args.command == 'social-card':
            url = manager.create_social_card(
                args.text, args.width, args.height,
                args.bg_color, args.text_color, args.font_size
            )
            if url and args.output:
                # Download and save the image
                response = requests.get(url)
                if response.status_code == 200:
                    with open(args.output, 'wb') as f:
                        f.write(response.content)
                    print(f"💾 Saved social card as: {args.output}")

        elif args.command == 'info':
            manager.get_image_info(args.public_id)

        elif args.command == 'batch':
            manager.batch_upload(args.files, args.folder)

    except KeyboardInterrupt:
        print("\n❌ Operation cancelled by user")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()
