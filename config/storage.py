# Gets the file extension, such as .jpg
import os
# Lets us set an expiry time for NID links
import time
# Makes random, unique file names
import uuid
# Downloads a file from a web address
from urllib.request import urlopen

# The Cloudinary library and its upload and link tools
import cloudinary
# Tool for asking Cloudinary about a stored file
import cloudinary.api
# Cloudinary's error types, such as "not found"
import cloudinary.exceptions
import cloudinary.uploader
import cloudinary.utils
# Wraps downloaded bytes as a Django file
from django.core.files.base import ContentFile
# Django's base class for file storage
from django.core.files.storage import Storage


# Our own storage: Django calls these methods for every upload field
class CloudinaryStorage(Storage):

    # Works out Cloudinary details from a name like nid_photos/abc.jpg
    def _details(self, name):
        # Split into "nid_photos/abc" and ".jpg"
        path, ext = os.path.splitext(name)
        options = {
            # Cloudinary treats audio as "video"
            'resource_type': 'video' if name.startswith('audio_intros/') else 'image',
            # NID photos are restricted; other files are public
            'type': 'authenticated' if name.startswith('nid_photos/') else 'upload',
        }
        # Return the Cloudinary ID, the format and the options
        return f'sajiloshram/{path}', ext.lstrip('.'), options

    # Runs when a file is uploaded
    def _save(self, name, content):
        # Keep the folder, such as nid_photos
        folder = os.path.dirname(name)
        # Keep the extension, in lowercase
        ext = os.path.splitext(name)[1].lower()
        # Replace the original name with a random one
        name = f'{folder}/{uuid.uuid4().hex}{ext}'
        public_id, _, options = self._details(name)
        # Send the file to Cloudinary
        cloudinary.uploader.upload(content, public_id=public_id, **options)
        # This short name is what the database stores
        return name

    # Gives the web address of a file
    def url(self, name):
        public_id, ext, options = self._details(name)
        # For NID photos, make a link that expires in 10 minutes
        if options['type'] == 'authenticated':
            return cloudinary.utils.private_download_url(
                public_id, ext, expires_at=int(time.time()) + 600, **options
            )
        # For other files, make a normal HTTPS link
        return cloudinary.utils.cloudinary_url(
            public_id, format=ext, secure=True, **options
        )[0]

    # Runs when Django needs to read a file back
    def _open(self, name, mode='rb'):
        with urlopen(self.url(name)) as response:
            return ContentFile(response.read(), name=name)

    # Our names are random, so a new one is never already taken
    def exists(self, name):
        return False

    # Removes a file from Cloudinary
    def delete(self, name):
        public_id, _, options = self._details(name)
        cloudinary.uploader.destroy(public_id, invalidate=True, **options)

        
    # Gives a file's size in bytes
    def size(self, name):
        # Find the file's Cloudinary ID and options
        public_id, _, options = self._details(name)
        try:
            # Ask Cloudinary for the file's details and take its size
            return cloudinary.api.resource(public_id, **options)['bytes']
        # Older files in media/ were never uploaded to Cloudinary
        except cloudinary.exceptions.NotFound:
            # Report 0 so editing the profile doesn't crash
            return 0