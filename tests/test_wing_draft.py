from copy import deepcopy
import hmac
import json
import tempfile
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/coupang-wing-upload/scripts"))
from wing_draft import LOGISTICS, PRODUCTS, WingError, authorization, build_draft, post_once, response_succeeded, save_draft, validate_category


def product():
    return {
        "displayCategoryCode": 12345,
        "displayProductName": "테스트용 유모차 핸드머프",
        "vendorUserId": "test-seller",
        "saleStartedAt": "2026-12-06T00:00:00",
        "outboundShippingPlaceCode": "123",
        "returnCenterCode": "456",
        "returnChargeName": "테스트 담당자",
        "companyContactNumber": "02-1234-5678",
        "returnZipCode": "12345",
        "returnAddress": "테스트시",
        "returnAddressDetail": "가상건물",
        "returnCharge": 2500,
        "deliveryChargeOnReturn": 2500,
        "deliveryMethod": "SEQUENCIAL",
        "deliveryCompanyCode": "CJGLS",
        "deliveryChargeType": "FREE",
        "deliveryCharge": 0,
        "remoteAreaDeliverable": "N",
        "unionDeliveryType": "NOT_UNION_DELIVERY",
        "afterServiceInformation": "구매 후 고객센터 문의",
        "afterServiceContactNumber": "02-1234-5678",
        "items": [{
            "itemName": "매트 블랙 / 1세트",
            "externalVendorSku": "test-handmuff-black-1",
            "salePrice": 21900,
            "maximumBuyCount": 3,
            "unitCount": 1,
            "attributes": [
                {"attributeTypeName": "색상", "attributeValueName": "매트 블랙"},
                {"attributeTypeName": "수량", "attributeValueName": "1세트"},
            ],
            "notices": [{"noticeCategoryName": "기타", "noticeCategoryDetailName": "제조사", "content": "가상 제조사"}],
            "certifications": [{"certificationType": "NOT_REQUIRED"}],
            "representativeImage": "https://assets.example.com/representative.jpg",
            "additionalImages": ["https://assets.example.com/extra.png"],
            "detailImages": ["https://assets.example.com/one.webp?file=a&color=b", "https://assets.example.com/two.webp"],
            "searchTags": ["핸드머프", "유모차 장갑", "핸드머프"],
        }],
    }


class WingDraftTest(unittest.TestCase):
    def test_maps_approved_defaults_and_preserves_webp_order(self):
        raw = product()
        original = deepcopy(raw)
        payload = build_draft(raw)
        item = payload["items"][0]
        self.assertEqual(raw, original)
        self.assertIs(payload["requested"], False)
        self.assertEqual(payload["brand"], "GENERIC")
        self.assertEqual(payload["saleEndedAt"], "2099-12-31T00:00:00")
        self.assertEqual(payload["sellerProductName"], payload["displayProductName"])
        self.assertEqual(item["salePrice"], 21900)
        self.assertEqual(item["originalPrice"], 43800)
        self.assertEqual(item["outboundShippingTimeDay"], 3)
        self.assertEqual(item["maximumBuyForPerson"], 0)
        self.assertEqual(item["taxType"], "TAX")
        self.assertEqual(item["autoPricingInfo"], {"active": False})
        self.assertEqual(item["searchTags"], ["핸드머프", "유모차 장갑"])
        self.assertEqual([entry["imageType"] for entry in item["images"]], ["REPRESENTATION", "DETAIL"])
        self.assertEqual(item["contents"], [
            {"contentsType": "IMAGE_NO_SPACE", "contentDetails": [{
                "detailType": "IMAGE", "content": "https://assets.example.com/one.webp?file=a&color=b",
            }]},
            {"contentsType": "IMAGE_NO_SPACE", "contentDetails": [{
                "detailType": "IMAGE", "content": "https://assets.example.com/two.webp",
            }]},
        ])

    def test_blocks_approval_missing_price_and_unsubstantiated_reference_price(self):
        for change in ({"requested": True}, {"displayCategoryCode": 0}):
            draft = product() | change
            with self.assertRaises(WingError):
                build_draft(draft)
        for change in ({"salePrice": None}, {"originalPrice": 40000}, {"detailImages": []}):
            draft = product()
            draft["items"][0].update(change)
            with self.assertRaises(WingError):
                build_draft(draft)

    def test_applies_yellowpick_manufacturer_notice_and_uses_supplied_material_value(self):
        for factory, expected in ((None, "옐로픽 협력사"), ("", "옐로픽 협력사"),
                                  ("Sample Textile Factory", "Sample Textile Factory")):
            with self.subTest(factory=factory):
                draft = product()
                draft["manufacture"] = factory
                draft["items"][0]["notices"] = [
                    {"noticeCategoryName": "패션잡화", "noticeCategoryDetailName": "제조자(수입자)", "content": ""},
                    {"noticeCategoryName": "패션잡화", "noticeCategoryDetailName": "소재",
                     "content": "겉감 폴리에스터, 안감 양털(공급처 표기)"},
                ]
                payload = build_draft(draft)
                self.assertEqual(payload["manufacture"], expected)
                manufacturer, material = payload["items"][0]["notices"]
                self.assertEqual(manufacturer["content"], f"{expected} (수입자: 옐로픽)")
                self.assertEqual(material["content"], "겉감 폴리에스터, 안감 양털")

    def test_accepts_explicit_draft_price_and_preserves_overrides(self):
        for original_price, evidence in ((21900, None), (43800, None), (45000, "공식 권장소비자가")):
            with self.subTest(original_price=original_price):
                draft = product()
                draft["saleEndedAt"] = "2027-01-01T00:00:00"
                draft["items"][0].update(originalPrice=original_price, originalPriceEvidence=evidence)
                payload = build_draft(draft)
                self.assertEqual(payload["saleEndedAt"], draft["saleEndedAt"])
                self.assertEqual(payload["items"][0]["originalPrice"], original_price)
                self.assertNotIn("originalPriceEvidence", payload["items"][0])

    def test_computes_signature_over_exact_urlencoded_query(self):
        date = "261206T040000Z"
        query = "sellerProductName=%ED%95%B8%EB%93%9C%EB%A8%B8%ED%94%84"
        expected = hmac.digest(b"test-secret", (date + "GET" + PRODUCTS + query).encode(), "sha256").hex()
        header = authorization({"access_key": "test-access", "secret_key": "test-secret"}, date, "GET", PRODUCTS, query)
        self.assertTrue(header.endswith(f"signed-date={date}, signature={expected}"))
        self.assertNotIn("test-secret", header)

    def test_checks_purchase_values_and_required_notices_against_metadata(self):
        payload = build_draft(product())
        metadata = {
            "isAllowSingleItem": True,
            "attributes": [
                {"attributeTypeName": "색상", "required": "MANDATORY", "groupNumber": "NONE"},
                {"attributeTypeName": "수량", "required": "MANDATORY", "groupNumber": "NONE",
                 "dataType": "NUMBER", "usableUnits": ["세트"]},
                {"attributeTypeName": "성별", "inputType": "SELECT", "inputValues": ["남녀공용-성인용"], "exposed": "NONE"},
            ],
            "noticeCategories": [{
                "noticeCategoryName": "기타",
                "noticeCategoryDetailNames": [{"noticeCategoryDetailName": "제조사", "required": "MANDATORY"}],
            }],
            "certifications": [{"certificationType": "NOT_REQUIRED"}],
        }
        payload["items"][0]["attributes"].append({"attributeTypeName": "성별", "attributeValueName": "남녀공용-성인용"})
        validate_category(payload, metadata)
        self.assertEqual(payload["items"][0]["attributes"][-1]["exposed"], "NONE")
        metadata["isAllowSingleItem"] = False
        validate_category(payload, metadata)
        payload["items"][0]["attributes"][1]["attributeValueName"] = "1개"
        with self.assertRaisesRegex(WingError, "수량"):
            validate_category(payload, metadata)
        payload["items"][0]["attributes"][1]["attributeValueName"] = "1세트"
        payload["items"][0]["notices"][0]["noticeCategoryDetailName"] = "잘못된 고시"
        with self.assertRaisesRegex(WingError, "제조사"):
            validate_category(payload, metadata)

    def test_shipping_endpoint_has_a_distinct_success_envelope(self):
        self.assertTrue(response_succeeded("200", LOGISTICS, {"content": [], "pagination": {}}))
        self.assertFalse(response_succeeded("200", PRODUCTS, {"content": [], "pagination": {}}))
        self.assertFalse(response_succeeded("403", LOGISTICS, {"content": [], "pagination": {}}))

    def test_leaves_an_uncertain_post_pending_and_blocks_resending(self):
        calls = []
        with tempfile.TemporaryDirectory() as work:
            journal = Path(work)
            payload = build_draft(product()) | {"vendorId": "A123"}

            def timed_out(method, path, query, body):
                calls.append(method)
                raise WingError("테스트 타임아웃")

            with self.assertRaisesRegex(WingError, "타임아웃"):
                post_once(timed_out, journal, "POST", PRODUCTS, body=payload)
            with self.assertRaisesRegex(WingError, "이전 저장 요청"):
                post_once(timed_out, journal, "POST", PRODUCTS, body=payload)
            self.assertEqual(calls, ["POST"])
            self.assertEqual(json.loads(next(journal.glob("*.json")).read_text())["state"], "pending")

    def test_checks_second_results_page_before_create(self):
        payload = build_draft(product())

        def later_duplicate(method, path, query=None, body=None):
            self.assertEqual(method, "GET", "중복 검색이 끝나기 전 쓰기 요청")
            self.assertEqual(path, PRODUCTS)
            if query.get("nextToken") == 2:
                return {"data": [{"sellerProductId": 81, "sellerProductName": payload["sellerProductName"]}]}
            return {"data": [], "nextToken": 2}

        with self.assertRaisesRegex(WingError, "81"):
            save_draft(later_duplicate, payload, "A123")

    def test_pending_sku_blocks_resending_under_a_different_title(self):
        with tempfile.TemporaryDirectory() as work:
            journal = Path(work)
            payload = build_draft(product()) | {"vendorId": "A123"}

            def timed_out(method, path, query, body):
                raise WingError("테스트 타임아웃")

            with self.assertRaisesRegex(WingError, "타임아웃"):
                post_once(timed_out, journal, "POST", PRODUCTS, body=payload)
            other_name = payload | {"sellerProductName": "수정된 상품명"}
            with self.assertRaisesRegex(WingError, "이전 저장 요청"):
                post_once(timed_out, journal, "POST", PRODUCTS, body=other_name)

    def test_posts_new_product_to_api_path_with_previous_draft_in_journal(self):
        with tempfile.TemporaryDirectory() as work:
            journal = Path(work)
            (journal / "other.json").write_text(json.dumps({
                "state": "acknowledged", "vendorId": "A123", "name": "이전상품", "skus": ["old-sku"],
            }))
            payload = build_draft(product()) | {"vendorId": "A123"}

            def request(method, path, query, body):
                self.assertEqual(path, PRODUCTS)
                return {"data": 42}

            self.assertEqual(post_once(request, journal, "POST", PRODUCTS, body=payload), {"data": 42})

    def test_maps_raengol_publication_by_full_file_path(self):
        raw = product()
        item = raw["items"][0]
        root = "랭올/쿠팡/01_이번주/핸드머프"
        item["representativeImage"] = root + "/썸네일/대표.png"
        item["additionalImages"] = [root + "/추가이미지/추가.png"]
        item["detailImages"] = [root + "/상세페이지/section-01.webp", root + "/상세페이지/section-02.webp"]
        images = [
            {"path": item["detailImages"][1], "url": "https://drive.example.com/api/p/two.webp"},
            {"path": item["representativeImage"], "url": "https://drive.example.com/api/p/representative.png"},
            {"path": item["additionalImages"][0], "url": "https://drive.example.com/api/p/extra.png"},
            {"path": item["detailImages"][0], "url": "https://drive.example.com/api/p/one.webp"},
        ]
        result = build_draft(raw, images)["items"][0]
        self.assertEqual(result["images"][0]["vendorPath"], images[1]["url"])
        self.assertEqual(result["images"][1]["vendorPath"], images[2]["url"])
        self.assertEqual([entry["contentDetails"][0]["content"] for entry in result["contents"]],
                         [images[3]["url"], images[0]["url"]])
        self.assertRaisesRegex(WingError, "section-01.webp", build_draft, raw, images[:-1])

    def test_rejects_conflicting_public_links_for_one_file(self):
        links = [
            {"path": "랭올/대표.png", "url": "https://drive.example.com/api/p/one.png"},
            {"path": "랭올/대표.png", "url": "https://drive.example.com/api/p/two.png"},
        ]
        with self.assertRaisesRegex(WingError, "동일 파일"):
            build_draft(product(), links)

    def test_rejects_long_representative_url(self):
        raw = product()
        raw["items"][0]["representativeImage"] += "a" * 200
        with self.assertRaisesRegex(WingError, "200"):
            build_draft(raw)

    def test_blocks_duplicates_and_requeries_only_once_after_create(self):
        payload = build_draft(product())
        calls = []

        def duplicate(method, path, query=None, body=None):
            calls.append((method, path))
            return {"data": [{"sellerProductId": 99, "sellerProductName": payload["sellerProductName"]}]}

        with self.assertRaisesRegex(WingError, "99"):
            save_draft(duplicate, payload, "A123")
        self.assertTrue(all(method == "GET" for method, _ in calls))

        calls.clear()

        def api(method, path, query=None, body=None):
            calls.append((method, path))
            if method == "POST":
                self.assertIs(body["requested"], False)
                self.assertEqual(body["vendorId"], "A123")
                return {"data": 42}
            if path.endswith("/42"):
                return {"data": {"sellerProductId": 42, "statusName": "임시저장"}}
            return {"data": []}

        result = save_draft(api, payload, "A123")
        self.assertEqual(result["sellerProductId"], 42)
        self.assertEqual(result["statusName"], "임시저장")
        self.assertEqual(sum(method == "POST" for method, _ in calls), 1)
        self.assertEqual(calls[-1], ("GET", PRODUCTS + "/42"))

    def test_requeries_existing_id_when_draft_status_takes_time(self):
        calls = []
        statuses = iter(("SAVING", "임시저장"))

        def api(method, path, query=None, body=None):
            calls.append((method, path))
            if method == "POST":
                return {"data": 42}
            if path == PRODUCTS + "/42":
                return {"data": {"sellerProductId": 42, "statusName": next(statuses), "requested": False}}
            return {"data": []}

        with patch("time.sleep"):
            saved = save_draft(api, build_draft(product()), "A123")

        self.assertEqual(saved["statusName"], "임시저장")
        self.assertEqual(calls.count(("POST", PRODUCTS)), 1)
        self.assertEqual(calls.count(("GET", PRODUCTS + "/42")), 2)


if __name__ == "__main__":
    unittest.main()
