from .msg import Msg
from .protobuf import resource_extractor_pb2


class ResourceExtractorRequest(Msg):

    def __init__(self, *args, **kwargs):
        instance = resource_extractor_pb2.ResourceExtractorRequest()
        super(ResourceExtractorRequest, self).__init__(instance, args, kwargs)


class ResourceExtractorRequestList(Msg):

    def __init__(self, *args, **kwargs):
        instance = resource_extractor_pb2.ResourceExtractorRequestList()
        super(ResourceExtractorRequestList, self).__init__(instance, args, kwargs)


class ResourceExtractorResponse(Msg):

    def __init__(self, *args, **kwargs):
        instance = resource_extractor_pb2.ResourceExtractorResponse()
        super(ResourceExtractorResponse, self).__init__(instance, args, kwargs)


class ResourceExtractorResponseList(Msg):

    def __init__(self, *args, **kwargs):
        instance = resource_extractor_pb2.ResourceExtractorResponseList()
        super(ResourceExtractorResponseList, self).__init__(instance, args, kwargs)
