from urllib.parse import urlparse
from rest_framework import serializers

class YouTubeOnlyValidator:
    def __init__(self, field='material_url'):
        self.field = field

    def __call__(self, attrs):
        url = attrs.get(self.field)
        if url:
            parsed = urlparse(url)
            if 'youtube.com' not in parsed.netloc and 'youtu.be' not in parsed.netloc:
                raise serializers.ValidationError({
                    self.field: "Разрешены только ссылки на youtube.com / youtu.be"
                })
        return attrs