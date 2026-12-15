import base64
import unittest

from google.protobuf import json_format
from kombu import serialization
from kombu.utils import json as kombu_json

from adsmsg import ResourceExtractorRequest, ResourceExtractorRequestList, \
    ResourceExtractorResponse, ResourceExtractorResponseList, Status
from adsmsg.msg import Msg
from adsmsg.protobuf import resource_extractor_pb2


def adsmsg_converter(dct):
    if '__adsmsg__' in dct:
        cls, data = dct['__adsmsg__']
        return Msg.loads(cls, base64.b64decode(data))
    return dct


def adsmsg_loads(data):
    def loads_with_object_hook(value):
        return kombu_json.json.loads(value, object_hook=adsmsg_converter)

    return kombu_json.loads(data, _loads=loads_with_object_hook)


class TestResourceExtractor(unittest.TestCase):

    def setUp(self):
        serialization.register(
            'adsmsg',
            kombu_json.dumps,
            adsmsg_loads,
            content_type='application/x-adsmsg',
            content_encoding='utf-8',
        )

    def tearDown(self):
        serialization.unregister('adsmsg')

    def test_wrapper_construction_and_fields(self):
        request = ResourceExtractorRequest(
            scix_id='scix-request',
            bibcode='2026Test....1A',
            body='Article body',
            das='Data availability statement',
            acknowledgments='Acknowledgments',
            aas_data_links=['https://example.org/one', 'https://example.org/two'],
            source_version='request-v1',
            status='new',
        )

        self.assertIsInstance(request.data, resource_extractor_pb2.ResourceExtractorRequest)
        self.assertEqual(request.scix_id, 'scix-request')
        self.assertEqual(request.bibcode, '2026Test....1A')
        self.assertEqual(request.body, 'Article body')
        self.assertEqual(request.das, 'Data availability statement')
        self.assertEqual(request.acknowledgments, 'Acknowledgments')
        self.assertEqual(list(request.aas_data_links), [
            'https://example.org/one',
            'https://example.org/two',
        ])
        self.assertEqual(request.source_version, 'request-v1')
        self.assertEqual(request.status, Status.new)
        restored_request = ResourceExtractorRequest.deserializer(request.serialize())
        self.assertIsInstance(restored_request, ResourceExtractorRequest)
        self.assertEqual(restored_request.data, request.data)

        request_list = ResourceExtractorRequestList(
            resource_requests=[request.data],
            status='active',
        )
        self.assertIsInstance(
            request_list.data,
            resource_extractor_pb2.ResourceExtractorRequestList,
        )
        self.assertEqual(request_list.status, Status.active)
        self.assertEqual(request_list.resource_requests[0].scix_id, 'scix-request')

        response = ResourceExtractorResponse(
            scix_id='scix-response',
            bibcode='2026Test....2B',
            resources=['10.1000/one', 'https://example.org/resource'],
            source_version='response-v1',
            status='updated',
        )
        self.assertIsInstance(response.data, resource_extractor_pb2.ResourceExtractorResponse)
        self.assertEqual(response.scix_id, 'scix-response')
        self.assertEqual(response.bibcode, '2026Test....2B')
        self.assertEqual(list(response.resources), [
            '10.1000/one',
            'https://example.org/resource',
        ])
        self.assertEqual(response.source_version, 'response-v1')
        self.assertEqual(response.status, Status.updated)
        restored_response = ResourceExtractorResponse.deserializer(response.serialize())
        self.assertIsInstance(restored_response, ResourceExtractorResponse)
        self.assertEqual(restored_response.data, response.data)

        response_list = ResourceExtractorResponseList(
            resource_responses=[response.data],
            status='deleted',
        )
        self.assertIsInstance(
            response_list.data,
            resource_extractor_pb2.ResourceExtractorResponseList,
        )
        self.assertEqual(response_list.status, Status.deleted)
        self.assertEqual(response_list.resource_responses[0].scix_id, 'scix-response')

    def test_parse_dict_populates_request_and_response_lists(self):
        request_list = ResourceExtractorRequestList()
        json_format.ParseDict({
            'resource_requests': [{
                'scix_id': 'request-one',
                'bibcode': '2026Test....3C',
                'body': 'Body',
                'das': 'DAS',
                'acknowledgments': 'Thanks',
                'aas_data_links': ['first', 'second'],
                'source_version': 'source-request',
                'status': 'new',
            }],
            'status': 'active',
        }, request_list)
        self.assertEqual(request_list.resource_requests[0].scix_id, 'request-one')
        self.assertEqual(
            list(request_list.resource_requests[0].aas_data_links),
            ['first', 'second'],
        )
        self.assertEqual(request_list.resource_requests[0].source_version, 'source-request')
        self.assertEqual(request_list.resource_requests[0].status, Status.new)

        response_list = ResourceExtractorResponseList()
        json_format.ParseDict({
            'resource_responses': [{
                'scix_id': 'response-one',
                'bibcode': '2026Test....4D',
                'resources': ['first-resource', 'second-resource'],
                'source_version': 'source-response',
                'status': 'updated',
            }],
            'status': 'active',
        }, response_list)
        self.assertEqual(response_list.resource_responses[0].scix_id, 'response-one')
        self.assertEqual(
            list(response_list.resource_responses[0].resources),
            ['first-resource', 'second-resource'],
        )
        self.assertEqual(response_list.resource_responses[0].source_version, 'source-response')
        self.assertEqual(response_list.resource_responses[0].status, Status.updated)

    def test_request_list_round_trips(self):
        message = ResourceExtractorRequestList(status='new')
        json_format.ParseDict({
            'resource_requests': [
                {
                    'scix_id': 'request-one',
                    'bibcode': '2026Test....5E',
                    'aas_data_links': ['one', 'two'],
                    'source_version': 'v1',
                    'status': 'new',
                },
                {
                    'scix_id': 'request-two',
                    'bibcode': '2026Test....6F',
                    'aas_data_links': ['three'],
                    'source_version': 'v2',
                    'status': 'updated',
                },
            ],
            'status': 'new',
        }, message)

        self._assert_round_trips(
            message,
            ResourceExtractorRequestList,
            'resource_requests',
            ['request-one', 'request-two'],
        )

    def test_response_list_round_trips(self):
        message = ResourceExtractorResponseList()
        json_format.ParseDict({
            'resource_responses': [
                {
                    'scix_id': 'response-one',
                    'bibcode': '2026Test....7G',
                    'resources': ['one', 'two'],
                    'source_version': 'v1',
                    'status': 'updated',
                },
                {
                    'scix_id': 'response-two',
                    'bibcode': '2026Test....8H',
                    'resources': ['three'],
                    'source_version': 'v2',
                    'status': 'deleted',
                },
            ],
            'status': 'updated',
        }, message)

        self._assert_round_trips(
            message,
            ResourceExtractorResponseList,
            'resource_responses',
            ['response-one', 'response-two'],
        )

    def _assert_round_trips(self, message, expected_type, records_field, expected_ids):
        protobuf_result = expected_type.deserializer(message.serialize())
        self.assertIsInstance(protobuf_result, expected_type)
        self._assert_preserved(protobuf_result, records_field, expected_ids)

        cls, data = message.dump()
        dump_result = Msg.loads(cls, data)
        self.assertIsInstance(dump_result, expected_type)
        self._assert_preserved(dump_result, records_field, expected_ids)

        content_type, encoding, payload = serialization.dumps(message, serializer='adsmsg')
        kombu_result = serialization.loads(payload, content_type, encoding)
        self.assertIsInstance(kombu_result, expected_type)
        self._assert_preserved(kombu_result, records_field, expected_ids)

    def _assert_preserved(self, message, records_field, expected_ids):
        records = getattr(message, records_field)
        self.assertEqual([record.scix_id for record in records], expected_ids)
        self.assertEqual(
            [record.bibcode for record in records],
            ['2026Test....5E', '2026Test....6F']
            if records_field == 'resource_requests'
            else ['2026Test....7G', '2026Test....8H'],
        )
        self.assertEqual([record.source_version for record in records], ['v1', 'v2'])
        self.assertEqual([record.status for record in records], [Status.new, Status.updated]
                         if records_field == 'resource_requests'
                         else [Status.updated, Status.deleted])
        repeated_field = 'aas_data_links' if records_field == 'resource_requests' else 'resources'
        self.assertEqual(list(getattr(records[0], repeated_field)), ['one', 'two'])
        self.assertEqual(list(getattr(records[1], repeated_field)), ['three'])
        self.assertEqual(message.status, Status.new
                         if records_field == 'resource_requests'
                         else Status.updated)


if __name__ == '__main__':
    unittest.main()
