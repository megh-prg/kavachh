from kavach.privacy import mask


def test_masks_phone_numbers():
    assert mask("call 9876543210") == "call [PHONE]"
    assert mask("call +91 98765 43210") == "call [PHONE]"


def test_does_not_mask_toll_free_or_amounts():
    assert mask("call 1800 1234, pay Rs 500") == "call 1800 1234, pay Rs 500"


def test_masks_aadhaar_card_email_upi():
    assert mask("aadhaar 1234 5678 9012") == "aadhaar [AADHAAR]"
    assert mask("card 4111 1111 1111 1111") == "card [CARD]"
    assert mask("mail me at a.b@example.com") == "mail me at [EMAIL]"
    assert mask("pay to rahul@okaxis") == "pay to [UPI_ID]"
