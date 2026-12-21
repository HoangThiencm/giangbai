# -*- coding: utf-8 -*-
import os
import sys

# Import helper functions
sys.path.insert(0, os.path.dirname(__file__))
from process_audio_transcripts import create_formatted_docx, save_text_file

# ==============================================================================
# 1. THOẠI 261127_214655 - NGUYÊN VĂN (VERBATIM TRANSCRIPT)
# ==============================================================================
TITLE_1_RAW = "BẢN BÓC TÁCH NỘI DUNG GHI ÂM KHAI THỊ TÂM LINH & MẬT TÔNG"
SUB_1_RAW = "(Nguồn: Thoại 261127_214655.m4a — Thời gian xử lý: 27/11/2026)"

TEXT_1_RAW_PARAGRAPHS = [
    "Sư Phụ: Mang cái hạnh nguyện vào đời tu tập. Dù họ mang cái hạnh nguyện đó, làm hay không làm thì cái phước nó đều tròn. Các con phải nhớ điều đó.",
    "Sư Phụ: Giữa hai người, hai con ở chung một nhà, hai con phải cố gắng biết thương yêu nhau. Không dễ gì kiếm một người tu mà cùng đi trên một con đường, mà cùng đồng tâm hiệp lực vì Phật pháp. Đừng khởi những cái tâm phàm phu, hẹp hòi. Phải biết nương đỡ nhau. Khi một trong hai người có những tập khí, thì phải biết hạ mình, nương đỡ, không có dính mắc vào đó mà xả đi, học cái hạnh xả ly.",
    "Sư Phụ: Mỗi ai trên con đường tu cũng phải trổ ra cái nghiệp phàm. Đôi khi những cái tâm tính... rồi chưa nói những khi mà các con đi đâu đó, có những hương linh, chúng sanh họ gá vào để làm loạn pháp, loạn tâm. Kể cả hai con cũng vậy, không phải không có.",
    "Sư Phụ: Cho nên biết mình không được thì mình phải tự tĩnh lại. Tĩnh cái tâm coi xem mình hành xử vậy có đúng không? Coi nó... tại sao mình khởi ra như vậy, vì sao? Phải tĩnh cái tâm lại. Bất cứ chuyện gì cũng phải quán chiếu bản thân mình. Rõ chưa?",
    "Sư Phụ: Tại vì nó sẽ phá từ trong những mối quan hệ. Cho nên để cái tâm bình tĩnh lại, quán chiếu với cái tâm hoan hỷ, tự tại, thì các con vượt qua được. Nhớ nghe chưa!",
    "Sư Phụ: Đi càng dài, tu càng sâu thì càng thử thách. Thử thách trong huynh đệ trước, coi ứng xử ra sao. Tại sao lo cho chúng sanh ngoài kia được mà trong huynh đệ mình lại không lo được? Rõ chưa? Đôi khi mình nghĩ lo cho chúng sanh nhiều quá, nhưng việc nhà mình lại quên đi.",
    "Sư Phụ: Mình phải tu từ trong cái nhà, huynh đệ mình trước, trong đạo tràng trước, rồi mới đưa bước ra ngoài làm Phật sự. Từng bước, từng bước một.",
    "Sư Phụ: Cầm cái chuông, tốt cho Ngọc Liên... Ngọc Liên từ đây về sau những việc Phật sự không nên đi nhiều.",
    "Sư Phụ: Tập trung tư tưởng... Tập trung tư tưởng vào! (Tiếng chuông ngân vang thanh tịnh, đạo tràng trang nghiêm lắng đọng).",
    "Sư Phụ: Rồi, vì duyên nghiệp dược sư, duyên đến rồi đó. Ngọc Liên chuẩn bị...",
    "Đồng thanh tụng niệm: Nam mô Dược Sư Lưu Ly Quang Vương Phật. Nam mô Dược Sư Lưu Ly Quang Vương Phật. Nam mô Dược Sư Lưu Ly Quang Vương Phật. Nam mô Dược Sư Lưu Ly Quang Vương Phật. Nam mô Dược Sư Lưu Ly Quang Vương Phật. Nam mô Dược Sư Lưu Ly Quang Vương Phật. Nam mô Dược Sư Lưu Ly Quang Vương Phật. Nam mô Dược Sư Lưu Ly Quang Vương Phật...",
    "Sư Phụ: Được rồi.",
    "Sư Phụ: Nhà của con một tuần phải xông nước hai lần. Có giáp đạo tràng không? Mỗi lần chúng sanh về đông, mình phải xông nước, tẩy uế. Trước khi tối ngủ mình phải kiểm tra nhà cửa cẩn thận. Mật pháp, mình phải dùng pháp lệnh để trấn giữ nhà. Mỗi lần mình tu, mình ngồi hành pháp, quán cổ tự trấn nhà mình. Tại sao có pháp mà không xài?",
    "Sư Phụ: Chư vị, mình phải ấn trấn cái nhà của mình, tại đó là khu đất riêng. Khu đất của con, nó không có liên quan gì tới đạo tràng cả. Hiểu chưa?",
    "Sư Phụ: Cho nên mỗi lần mình tu tại gia đạo, dùng cái pháp của mình đã học được, trấn bốn góc nhà, trấn từ trên không trung đánh xuống.",
    "Tịnh Bảo: Dạ, con xin thỉnh Sư phụ chỉ dạy thêm về cách sử dụng chữ Vạn ấn trấn.",
    "Sư Phụ: Hôm nay tôn sư không có về. Quán cổ tự dập xuống thẳng ngôi nhà. Nhà mình to bao nhiêu thì quán cổ tự xuống bao nhiêu. Nguyên khu đất mình dài như vậy thì mình trấn hết. Mình để mình tu tập, mình phải giữ được bổn mạng của ngôi nhà. Các con không có hiểu, ít dùng tâm. Đôi khi các con tu tập mà các con mai một đi những diệu dụng, uổng lắm.",
    "Sư Phụ: Cho nên mình phải tinh ý một chút. Thứ hai, các con được nhân duyên về đạo tràng, sống đạo tràng để tu, thuận duyên ông bà Cửu Huyền trợ, thuận duyên cha mẹ hiện tiền trợ duyên. Các con không cần phải lo lắng gì nhiều, quan trọng là cái tâm ý hạ mình để quan tâm ông bà. Hiểu ý ta không?",
    "Sư Phụ: Đừng thấy ông bà Cửu Huyền họ không cần các con phải làm lớn lao. Những chuyện nhỏ nhặt, tinh tế trong cuộc sống hằng ngày, họ quan tâm điều đó. Đó là trách nhiệm của các con. Mình làm cái gì đầu tiên cũng phải nghĩ đến cha mẹ mình trước. Cha mẹ mình không có thiếu ăn, không thiếu vật chất, thiếu cái tình thương của các con. Rõ chưa?",
    "Sư Phụ: Mình làm cái gì từ việc nhỏ nhặt trong đời sống. Mình được ngày hôm nay là nhờ cha mẹ, phước của cha mẹ, phước của ông bà. Cho nên các con phải soi xét lại mình. Tại sao Tịnh Bảo, Thiện Nguyện hay nói bâng quơ bâng quơ, các con phải tinh ý một chút, các con chưa nhìn ra được.",
    "Sư Phụ: Rồi sắp tới lễ vía Tôn Sư, tới đó các con hướng tâm thông tri cho các đệ tử để chúng nó sắp xếp về dự lễ cho đông đủ, trang nghiêm. Cũng giống như mọi năm thôi, sẽ có lễ tạ pháp trong một năm đã hành và tu pháp ban ngày. Tạ Tôn Sư đầu tiên, tạ các ngài, tạ bề trên, cha mẹ.",
    "Sư Phụ: Mình phải làm tổ chức sao cho các đệ tử nó nhìn thấy mà nó trân quý cái pháp. Pháp rất tôn quý nên không phải muốn là được. Cái này các con phải soi xét. Buổi lễ làm sao không cần phải lớn lao, nhưng phải có ý nghĩa.",
    "Sư Phụ: Rồi cũng chuẩn bị hoa quả đầy đủ. Cũng sẽ có chướng ngại một chút, làm việc gì cũng có chướng ngại. Cho nên sắp xếp làm sao cho trên thuận dưới hòa. Từ đây tới đó tâm phải tịnh, nghĩ tới việc lớn. Có chướng ngại, sân si gì cũng phải định cái tâm lại. Có bực dọc cái gì cũng phải nghĩ tới việc lớn. Rõ chưa?",
    "Sư Phụ: Ta nghe Tịnh Bảo cũng có trình với Sư phụ bên Không, cũng muốn cúng các nơi nghĩa trang. Phát cái tâm đó rất tốt, nhưng khi đi phải soi xét người nào nên đi và người nào không nên đi. Người nào nhạy âm quá thì không nên đi. Tất nhiên làm những việc đó là mang lại lợi lạc cho chúng sanh, nhưng khi đi làm lợi lạc chúng sanh cũng phải gánh một phần nghiệp của chúng sanh. Một tháng đi một lần, khi đi phải cẩn trọng, để cho Sư phụ sắp xếp.",
    "Sư Phụ: Còn những người tại đạo tràng, cố gắng tu tập chuyển hóa. Bây giờ đạo tràng một tay Sư phụ cũng lo lắng, sắp xếp ổn. Nên nó cũng thuận duyên. Nhưng mà ta nhắc nhở lại, đôi khi thuận quá các con quên đi cái tâm tu. Cái thuận nó còn ghê gớm hơn cái nghịch. Nghịch cảnh nó còn biết phấn đấu, còn nhìn nhận lại để đạt được. Nhưng khi cái thuận lợi nó đến, không biết cái gì xảy ra. Cho nên tự soi xét lại chỗ này.",
    "Sư Phụ: Hằng ngày tu tập phải quán chiếu tham sân si của mình ra sao. Mình được ngày hôm nay để mình tu an yên, bình lặng. Càng bình lặng thì mình càng soi trong chính mình, cảm thấu, cảm thấu rõ được bản chất của vô thường, khổ và vô ngã.",
    "Sư Phụ: Khi thấu rồi thì mình nhìn thấy bản thân mình mượn cái thân này, còn phải thân, khẩu, ý của mình có tiết liệu được gì không? Cái hạnh của mình nó trau dồi tới đâu? Đừng để những cái an yên, cái bình lặng quên mất cái sự cố gắng của chính mình. Phải tự soi xét lại. Nhắc nhở thế giới này là huyễn.",
    "Sư Phụ: Nên cố gắng soi xét hằng ngày. Ngoài vấn đề cầu siêu ra cho chúng sanh, còn phải trau dồi cái hạnh của chính mình. Cái đó mới là cái mục đích chính để giải thoát trong cái trí tuệ. An yên, bình lặng để chúng ta cố gắng tham thiền, ngộ đạo. Ngộ những gì, thấu những gì, sửa những gì? Chứ không phải thuận bình lặng, an yên rồi chúng ta không thấy được trong chính mình.",
    "Sư Phụ: Cái này ta nhắc nhở, khai thị cho các con không phải bị dính trong cái thuận. Càng thuận, càng bình lặng thì chúng ta tu vi phải càng tiến chứ không phải giậm chân tại chỗ. Tu vi tiến ở đây là sự sở ngộ, chúng ta chuyển hóa cái thân để điều phục cái tâm. Khi cảnh giới, nghịch cảnh, tham sân si va chạm, ta lấy cái sự dụng công tu học, tu vi để thấy được đối diện với nghịch cảnh bằng cái gì.",
    "Sư Phụ: Cho nên mỗi các con phải tự lấy kính soi. Nghiệp lực dù có lớn bằng núi Tu-di cũng chẳng bằng nguyện lực. Phải lấy nguyện lực của mình đập tan nghiệp lực. Bên trong các con phải tự bài học. Giai đoạn này cố gắng, nhờ cái thuận duyên mà tu tập, cố gắng tham thiền ngộ đạo trong đó, để cái tinh khí thần càng ngày càng sáng, để hòa nhập, hòa hợp lại. Để cho những linh căn, linh hồn khác họ nhìn vào họ cũng tu. Chứ các con cứ tà tà... Không phải tà tà như vậy mà đi đặng. Càng tu thì phải hiểu đây là cái nhân duyên để mình đột phá trong cái tu của mình, sở ngộ tiếp tục.",
    "Sư Phụ: Tự quán chiếu, chứ sống trong cái bình lặng, không thuận duyên ma nó kéo, nương chiều theo nó. Cho nên tự nhắc nhở mình là người tu, luôn luôn giữ được chánh niệm trong sự thức tỉnh của chính mình. Nhắc các con đây cũng nhắc các đấng thiên hộ, hộ pháp đó. Ở trên các ngài, Sư phụ Hư Không đã sắp xếp ổn định từ trong ra ngoài. Không phải nghĩ như vậy à là việc của các ngài. Mình thấy được cái sự gia trì của các ngài thì bản thân mình phải cố gắng, mình được cái phước các ngài sắp xếp thì mình phải cố gắng 100% trong đó. Phải làm sao cho đạo tràng, cho những chúng sanh, những xác mà họ nương gá vào đó, những nơi mà mình hộ trì nó phải được thịnh vượng.",
    "Sư Phụ: Chứ không phải vì hiểu được à bề trên có các ngài lo, gặp nạn thì tìm các ngài, không phải! Mình phải lấy cái phước của mình để chuyển hóa cái kiếp nạn sắp tới. Chứ khi gặp nạn rồi chạy về ôm chân Phật xin cứu thì còn kịp gì nữa? Màn này là màn nghiệp lực của chúng sanh trổ ra. Mỗi người phải tự chuyển hóa linh hồn của mình, phải bước lên một cái tầng cao, có bước vượt bậc. Tại các pháp hạnh của các con, các con muốn hành, các con phải thương. Các con dạy các đệ tử, đồ chúng, các con phải hơn nó. Các con hiểu chưa?",
    "Sư Phụ: Lâu lâu ta cũng quán chiếu nhìn thấy đạo tràng này các con có cái gì sai sót, ta nhắc nhở các con những cái để chuyển hóa cho nó được trọn. Nhắc nhở vẫn còn tâm phân biệt, xuất phát từ trong huynh đệ. Phải biết chia sẻ, trau dồi công phu tu tập trong cái tâm. Đừng để nó chai lì. Người học là phải học hoài. Học đây không phải là để hơn thua, thể hiện. Học đây là để sở ngộ nhiều cái, để ta học cái tinh hoa trong quá trình trau dồi sự học, để hiểu được coi cái ngã, cái sở học của mình.",
    "Sư Phụ: Ta mong các con ở đây quy tụ một nhà như vầy, mình phải làm gương. Chỉ có mấy huynh đệ thôi, nhưng cố gắng tạo ra một nhà bình lặng trong sự hỷ lạc để chúng sanh nương nhờ.",
    "Sư Phụ: Các con tại đạo tràng Tam Bảo này, dành một chút thời gian lâu lâu phụ lau dọn, chăm nom bàn thờ Tam Bảo, chăm nom các vị, để mình thể hiện cái tấm lòng của mình. Việc này là việc chung của đạo tràng, không riêng cho ai cả. Mình phải hiểu được sự tự giác trong chính bản thân. À, có người lo rồi... Không! Cái tinh thần hòa hợp, hòa hảo, tương trợ, tương ái đó là cái hạnh. Mình càng tu cao, mình càng đi sâu, mình phải làm những cái việc nhỏ lại để mình thấy mình nhỏ lại.",
    "Sư Phụ: Ta nói cái này các con để ý. Ai muốn cao, muốn làm ông này bà nọ, mình nhận việc làm người thấp nhất, để mình làm những việc thấp nhất. Từ những cái đó, hành động đó, vô tình là để cho cái sự đấng ghi nhận. Các con muốn nhiếp độ chúng sanh, các con phải nhiếp độ các con trước. Nơi cái chỗ này phải thông. Rất là nhỏ. Chăm từng cái, quét dọn, thấy được cái ý vị của đạo pháp. Các ngài không cần những thứ đó, ông bà không cần, nhưng mà cái tâm ở trước đó nhìn luôn rạng ngời.",
    "Sư Phụ: Giống như các con, lễ lạy trăm Phật cũng không bằng chăm nom ông bà. Mười phương chư Phật cũng từ cội nguồn mà ra. Nên cái đó phải nhớ. Ta nhắc nhở chỗ này để các con còn thấy mình còn thiếu sót nhiều.",
    "Sư Phụ: Nhắc vợ chồng Thiện Nguyện: các con cũng không có can thiệp sâu vào nghiệp duyên của vợ chồng. Đó là bài thi. Chỉ khuyên thôi. Gặp Thiện Nhẫn thì khuyên cho nó, gặp Thiện Nguyện cũng khuyên. Không đứng bên này cũng không đứng bên kia. Trung lập mà quy đạo, lấy đạo dung hòa vợ chồng. Các con cũng vậy, tránh thị phi, tránh lôi kéo, hiểu chưa? Kể cả các hàng đệ tử hay người này người kia, nói người này nói người kia là không nên. Kể cả công việc của chúng nó. Chúng ta lấy đạo chúng ta dung hòa, khuyên các con để cho nó đi xa.",
    "Sư Phụ: Nhớ nghe, phải học. Các con áp dụng cái này đi vào cuộc sống, các con không bị dính dáng vào những chuyện phiền não. Giữ được chính mình và giữ được cái đức của mình, gọi là trung đạo.",
    "Sư Phụ: Nên làm việc gì, các con trong tinh thần trung đạo của các con, các con cảm thấy sao?",
    "Sư Phụ: Cái thứ hai nữa, ta mong các con yêu thương bản thân, quan tâm đến cái thân của mình một chút. Trong cái thân của mình, không có cái thân này các con không tiến được tu vi cao. Nhờ cái thân này các con mới hành pháp, tu tập, nhận điển để chuyển. Các con phải biết quan tâm chăm sóc cái thân của mình. Trong thân của các con có nhiều tế bào, cùng với những oan gia trái chủ, những chúng sanh nương gá nơi đó. Các con phải dùng sự ảnh hưởng của năng lượng lành, năng lượng thần điển, đưa xuống tất cả đồng với cái tâm từ để lan tỏa hết cơ thể của mình. Đó là tình thương đối với cơ thể vật lý của mình. Có bất ổn thì mình cố gắng dùng những phương tiện của thế gian để mình bù đắp lại. Nuôi thân ở đây không phải để mình nuôi cái dục, mà mình nuôi thân ở đây là để chuyển cái tâm của mình, thân ổn tâm an.",
    "Sư Phụ: Các con có gì trình ta không?",
    "Tịnh Bảo: Bạch Thầy, con xin hỏi. Mọi năm vào dịp lễ vía Tôn Sư ngày 20 tháng 11, và ngày 17 tháng 11 là lễ vía của Đức Từ Phụ A Di Đà, mọi năm chúng con xin phép kết hợp chung vừa lễ vía Tôn Sư vừa lễ vía Đức Từ Phụ. Năm nay chúng con kết hợp chung hay tách riêng ạ?",
    "Sư Phụ: Nên kết hợp. Cứ ngày 17 đó thì mâm hoa quả đầy đủ, còn kết hợp thì làm một ngày cũng giống như mọi năm. Lễ vía của ai cũng đẹp, cũng hoằng hóa, kính hướng về cái hạnh.",
    "Tịnh Bảo: Bạch Thầy, con thưa thêm là hôm trước Sư phụ dạy giai đoạn này không hành pháp mà chỉ có niệm Phật thôi. Thì bây giờ tụi con xin lại quay lại để hành pháp có được không ạ?",
    "Sư Phụ: Tự nhiên. Ngài đã cho học cái pháp này. Pháp này Tịnh Bảo nó đã hành lâu rồi, nó cũng xin cho huynh đệ hành. Tại vì pháp này là khóa điện thân, tinh khí thần. Ta thấy các con dạo này các con phải cố gắng tu tập chuyển cái điểm. Phải lấy nhận được cái điện đó, niệm Phật nhưng phải nhận cái điện đó để nuôi chứ con, cho nó bài hàn khí.",
    "Sư Phụ: Có như vậy các con mới chuyển cái xác của các con được. Các con đi làm việc âm nhiều, cầu siêu nhiều mà các con không lấy cái điển mà nuôi cái thân thì âm khí nó thâm nhập, nó lấy hết năng lượng. Các con tu 10 bữa mà các con đi một bữa là âm khí nó vào liền.",
    "Tịnh Bảo: Dạ, vậy tụi con xin lại cái pháp này để tụi con hành.",
    "Sư Phụ: Hôm qua Tịnh Bảo cũng có trình với Sư phụ Hư Không, nhưng mà ngài nói để coi quán chiếu. Tại vì hai con cũng khổ giang. Cái pháp này nó không phù hợp. Nhưng mà sau một ngày quán chiếu thì ngài nhận định ta cũng phải theo. Các con phải kiên trì.",
    "Ngọc Thiển: Dạ bạch Thầy, tụi con có một cảm giác rất sợ khi Sư phụ nói không cho tụi con hành pháp nữa. Tụi con sợ tụi con mất đi cái cơ hội để chuyển hóa bản thân. Nên hôm nay nghe Sư phụ cho phép lại, tụi con mừng lắm ạ.",
    "Sư Phụ: Hôm qua Tịnh Bảo nó nói là ta khiến cho Tịnh Bảo nói, để thử phản ứng của các con ra sao. Thôi được rồi, để ta sẽ truyền cái pháp này cho. Như Ngọc Thiển cũng đang hành, nhưng mà hành không có tới đâu, nát bần bật.",
    "Sư Phụ: Ta nói rồi, không lên được Tam Bảo thì ngồi tại chỗ hành đúng chu kỳ. Cái pháp này lấy điện trên, lấy cái thanh điển trên kết hợp với năng lượng nuôi lục phủ ngũ tạng, đưa ra các tứ chi, lấy tinh khí thần hòa nhập lại làm một để trở về tam hoa tụ đỉnh. Nó rất là thông. Thần sắc Tịnh Bảo nó hành pháp đó thần sắc nó khác.",
    "Sư Phụ: Nhưng hành cái đó thời gian đầu các con phải tiết chế dục vọng, phải có kỷ luật với bản thân. Tại vì khí nó phát buộc phải dẫn, cố gắng dùng ý niệm để dẫn đi, nó mới lan tỏa ra. Hành pháp đó hỏa hầu nó sẽ đốt nóng sau xương sống của các con. Các con sẽ lúc nào cũng thấy tỏa nhiệt. Nhưng mà người các con đa số âm hàn khí nhiều thì lấy khí đó tỏa ra nó mới trục được, để dương khí nó lên. Các con biết tại sao các con bị âm hàn khí không? Dương các con không có. Người mà đầy đủ dương thì hàn không nhập được. Cho nên hành cái pháp đó để bổ sung dương khí cho mình.",
    "Sư Phụ: Hành cái pháp này, ba ngày đầu thì hành một buổi hai lần. Qua ngày thứ ba hành một lần vào buổi chiều tối. Còn hành sang buổi sáng thì các con sẽ rất là mệt, vì thần khí của các con chưa có sâu. Kết hợp với dương khí buổi sáng phần phật, các con ra cơ thể các con cố gắng vận động để cho những cơ bắp, xương cốt các con nó rã ra, nó mới hấp thu được. Cố gắng tập thể dục để xương cốt của mình nó giãn ra, những đường kinh mạch khi đẩy điển nó đi thông suốt.",
    "Sư Phụ: Các con ăn chay đôi khi thiếu chất, phải bổ sung những vi chất để cơ thể nạp năng lượng. Thiếu chất nó mới sinh bệnh tật. Thôi, nghiệp nó tan, tâm mở rộng lượng lên, thấy chưa, chuyển hóa rồi đó. Tịnh Quân nó đã bị Sư phụ quở cho rồi, còn con nữa đó.",
    "Sư Phụ: Nên mở cái tâm của mình ra, học cái hạnh Mẹ Quán Âm. Mẹ có bao giờ chấp tâm của con đâu. Hiểu không? Chỉ có con mới chấp con chứ. Mình học cái hạnh của Mẹ, mình mang cái từ bi của Mẹ.",
    "Sư Phụ: Thôi, ta cũng có đôi lời nhắc nhở chủ yếu về cái ngày lễ 20 tháng 11, lễ đó là lễ Tôn Sư, lễ này là lớn nhất trong đạo tràng. Các con ta cũng mong các con làm sao cho buổi lễ nó trang nghiêm, sắp xếp mọi thứ đâu vào đó, bằng cái tâm cung kính, tri ân Tôn Sư và các ngài. Biết đó là ngày của Tôn Sư nhưng chúng ta cũng phải tri ân lên chư Phật, chư vị, đều chung một đạo tràng cứu thoát chúng sanh, lợi lạc cõi đời.",
    "Sư Phụ: Và cũng mong các con những gì ta khai thị đó, tự chuyển hóa trong chính mình, coi mình ra sao, như thế nào, rồi tự nhắc nhở mình. Thuận duyên phải cố gắng tiến tu trong đạo, đừng quên nhắc bản thân mình, thuận quá mà quên đi tu. Rõ chưa? Trau dồi cái hạnh của mình càng ngày càng lớn, để tạo cái chính nguyện lực của mình, tịnh hóa đi. Rồi cố gắng quay về cha mẹ của các con, thời gian còn rất là ngắn ngủi, cố gắng từng ly từng tí lo lắng, chăm nom bà. Tính ra ông bà cũng có cái phước, không có ông bà thì đâu có các con. Các con phải hiểu điều đó. Nhờ ông bà mới sinh ra những người con.",
    "Sư Phụ: Còn con thì cố gắng vững cái tâm mạnh mẽ lên, không vì chút chuyện gì mà thối tâm. Tinh tấn tu tập hành trì, tiết chế cái khẩu của mình lại. Tu rồi mình nói những cái gì mang từ ái, phải khởi lòng từ hơn, không dính mắc những cái nhỏ nhặt. Cái gì xả ly được thì xả ly, học cái sự kham nhẫn trong đó. Rõ chưa?",
    "Sư Phụ: Rồi Ngọc Thiển với Ngọc Tây cố gắng nghe chưa. Tỷ muội huynh đệ ở chung một nhà, nương đỡ nhau. Đừng ai... đôi khi các con những người tu, các con đi Phật sự về, mỗi người thế nào ta nói đằng trước đằng sau cũng có chuyện. Chuyện này là do những hương linh chúng sanh nó gá về. Ông bà Cửu Huyền là một phần, còn những chúng sanh nó gá về nữa. Nên mình cảm thấy cái tâm của mình nó cảm thấy bất ổn thì thanh tịnh cái tâm lại, thỉnh nguyện lên Chín Tầng Trời, thỉnh nguyện lên Hộ Pháp, thỉnh nguyện lên ông bà cô bác: Trợ cho con, con cảm thấy đi Phật sự về tâm con bứt rứt, con cảm thấy khó chịu, sân si. Thỉnh các ngài trợ duyên cho con, đưa những hương linh này đi. Có những chúng sanh còn nhỏ họ bám víu vào cơ thể mình, mình phải hiểu để thanh tịnh tâm mình.",
    "Sư Phụ: Khi đi đâu về việc Phật sự các con cũng vậy, nếu tốt ở trước cửa các con có một nồi xông, các con bước vào xông hơi khói, để cho những hương linh họ bắt đầu về thỉnh nguyện đảnh lễ Phật. Khi đi thưa thì khi về trình: Con đã về tới, hôm nay con về đây con thỉnh nguyện thần lực của các ngài cùng với chư vị Long Thiên Bát Bộ hộ trì ở đây, đưa những hương linh có duyên với con về đạo tràng, đưa cho họ quy y tu, dùng cái sự thanh tịnh để trợ duyên cho mình. Nhắc nhớ nghe! Nhắc phải làm, chứ không phải à để đó.",
    "Sư Phụ: Có những cái ta nhắc, các ngài nhắc các con phải nhớ, phải ghi nhớ những chuyện nhỏ. Mình là người tu, đi về công việc đời thì không nói, nhưng về đạo pháp, lễ ông bà những cái nhỏ nhặt mà lại giúp mình hiểu được, nhắc nhở mình tu. Ta đi đâu cũng vậy, ta cũng thưa thỉnh với Sư phụ, thưa thỉnh với các ngài, ta mới tạ pháp. Hôm nay ta về đây ta được phép ta cũng phải trình Tôn Sư, trình các ngài. Các con được phép các con cũng phải nhắc nhở các việc, mình phải như thế để bước tiếp bước khác.",
    "Sư Phụ: Thôi, ta nhắc như vậy, các con cố gắng. Các con lớn hết rồi, tu những đâu có những cái gì to lớn đâu, hàng ngày dọn dẹp từng cái nhỏ nhoi. Còn ai muốn hơn, ai muốn cao, ai muốn xưng này xưng nọ thì mình thấp bé nhất xã hội, sống cho nó khỏe. Rõ chưa?",
    "Sư Phụ: Thôi, cũng muộn rồi, ta cũng phải quy vị, thôi ta về. Thôi ta chào các con nha. Cố gắng nhận điển và trì niệm Dược Sư, Chuẩn Đề.",
    "Sư Phụ: Ngọc Thiển có gì muốn trình ta không?",
    "Ngọc Thiển: Dạ không, con chỉ biết tri ân ơn trên thôi ạ.",
    "Sư Phụ: Ta thấy tâm con dạo này cũng chuyển hóa tốt. Cảm ơn Mẹ Lục Sắc Thánh Mẫu, cũng nhờ Sư phụ không bỏ chúng ta.",
    "Sư Phụ: Thôi, ta đi nha.",
    "Tịnh Bảo: Dạ, chúng con xin cung tiễn Sư phụ quy vị.",
    "Đồng thanh trì chú: Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha. Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha. Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha."
]

# ==============================================================================
# 2. THOẠI 261127_223511 - NGUYÊN VĂN (VERBATIM TRANSCRIPT)
# ==============================================================================
TITLE_2_RAW = "BẢN BÓC TÁCH NỘI DUNG GHI ÂM KHAI THỊ THƯỢNG HOÀNG VỀ ĐẠO TRÀNG"
SUB_2_RAW = "(Nguồn: Thoại 261127_223511.m4a — Thời gian xử lý: 27/11/2026)"

TEXT_2_RAW_PARAGRAPHS = [
    "Thượng Hoàng: Ta ngồi ta nghe chiều buông...",
    "Thượng Hoàng: Bởi vậy, buông lắng lại hết sự việc, bước tiếp dòng đời phía trước.",
    "Thượng Hoàng: Hôm trước các con về đảnh lễ Mẫu, hôm nay ta lại về. Có nhận ra ta không?",
    "Đệ tử: Dạ, chúng con kính lạy Thượng Hoàng.",
    "Đồng thanh xưng tán: Nam mô Ngọc Hoàng Thượng Đế Vô Cực Đại Thiên Tôn. Nam mô Ngọc Hoàng Thượng Đế Vô Cực Đại Thiên Tôn. Nam mô Ngọc Hoàng Thượng Đế Vô Cực Đại Thiên Tôn.",
    "Thượng Hoàng: Có cái gì lạ kỳ không?",
    "Thượng Hoàng: Nay ta về xem đạo tràng ra sao, coi các con còn nhớ ta không? Nhớ hay là đạo tràng quên mất rồi?",
    "Thượng Hoàng: Có người ngồi ảo sắc, thấy bảo là ta.",
    "Thượng Hoàng: Nay ta về đây, không biết các con có gì cho ta không? Có gì cho không?",
    "Đệ tử: Dạ, chúng con chỉ có tấm lòng thành kính dâng lên Thượng Hoàng ạ.",
    "Thượng Hoàng: Không bao giờ xin. Xin hao của tụi con.",
    "Thượng Hoàng: Thì còn buông chút duyên trần, các con ơi.",
    "Thượng Hoàng: Các con quên một điều: các con phải vận dụng cái khí thiên.",
    "Thượng Hoàng: Cái này ta nói sâu hơn một xíu, chớ không phải pháp của ta. Các con đã có được cái pháp hành để đi vào trong tâm thức. Các con quên rằng hòa nhập thiên. Khi các con hòa nhập thiên, cái này ta đang lấy pháp của thiền đạo.",
    "Thượng Hoàng: Trì danh hiệu của ta, trì danh hiệu... nhập lại.",
    "Thượng Hoàng: Có phải thiên địa hòa nhập vào trong đó, tan rã ra thiên? Muôn vị thiên có thiên, muôn vị địa có địa. Trong thiên địa hòa nhập vạn vật. Các linh hồn thể ở đâu ở đó. Khì cái chỗ này ra.",
    "Thượng Hoàng: Khi các con trì một câu chú niệm Phật, các con chẳng hạn như đạo tràng đang trì Chuẩn Đề. Khán Chuẩn Đề, câu chú Chuẩn Đề... nhập vô ngại ngã định.",
    "Thượng Hoàng: Các con quên, trì câu hồng danh Nam mô... nhập vào thế giới Tịnh Độ, mượn thiên địa để nhập.",
    "Thượng Hoàng: Những khi tịnh bảo mà đi làm việc Phật sự, để cái tâm nhập vô. Trì ngài Địa Tạng, Địa Tạng nhập Địa Tạng. Trì một vị nào đó, vị nhập vị đó.",
    "Thượng Hoàng: Thì cái này các con phải cảm ngộ trong thiền. Cảm ngộ. Chứ cơm áo gạo tiền, cảm ngộ cơm áo gạo tiền chi?",
    "Thượng Hoàng: Cảm ngộ công nghiệp việc làm, đem vào xoáy nghiệp. Ta nói cái này các con hiểu không?",
    "Đệ tử: Dạ, chúng con hiểu.",
    "Thượng Hoàng: Khâm nhập vô định.",
    "Thượng Hoàng: Có những cái sự nhiễu loạn trong cái thế giới này. Thiên địa này có những cái nhiễu loạn của năng lượng, nó nhiễu loạn cái tâm trì của tụi con. Tất nhiên có chánh thì các con hòa nhập thì các con hòa nhập tà niệm.",
    "Thượng Hoàng: Thì những lúc các con gặp tà niệm thì các con phải dùng cái chánh niệm: Không phải tư tưởng này không phải. Tỉnh ngay tức khắc. Cái này định lực của các con phải mạnh, các con mới hành được. Định lực các con yếu, tà tà, nó dẫn các con đi luôn, sẽ dẫn dắt.",
    "Thượng Hoàng: Nên ví dụ các con mà các con thấy tà niệm vọng tưởng, chớp nhoáng luôn mình kéo, không phải dập vào một vị đó, một vị mà mình biết một, vị đó sạch, vị đó tối thắng, nhập vào, đẩy cái năng lượng đó đi. Bắt đầu hội tụ lại năng lượng trong chính mình.",
    "Thượng Hoàng: Nên các con trong thời nay, các con đang lận đận từ lâu mà các con muốn nhập trong... nhập cái pháp. Còn một cái pháp nữa, là nhập cả tam thiên đại thiên thế giới. Như Tịnh Bảo xuất viện ra, thân thể... Tháp thì rất là... Anh để mấy cái tháp này của đạo sư các con dạy, nhưng hôm nay ta thấy vui về pháp... Ta mới chỉ cho các con về pháp nhập thiền.",
    "Thượng Hoàng: Mấy cái tháp này không phải. Thiện ý, tâm tu lấy pháp hành. Nên các con phải mật miên mật và đủ cái định các con mới ngộ.",
    "Thượng Hoàng: Tự hào là cái pháp gọi là tức tâm thành Phật. Con đã nghĩ một vị nào đó con mới nhập được cái hạnh, cái nguyện của họ và tương ưng. Đó là pháp.",
    "Thượng Hoàng: Còn hằng ngày các con còn cái thân phàm này, sống cuộc đời phàm này, các con phải nuôi dưỡng cái tâm Bồ-đề, nuôi dưỡng cái hạnh nguyện. Có nhiều người thấy thời nay nói tánh, kiến tánh, không thấy sống. Cái người đã chứng vào trong tánh là người họ sống thản nhiên tự tại. Họ thấy đó đó, nhưng mà họ nuôi dưỡng cái nguyện của họ, chứ không phải họ tận vào đấy, ta thấy tánh ta đi bạt mạng.",
    "Thượng Hoàng: Người thấy cái tánh là người như như bất động. Là sao? Là cái người này họ không có mang cầu vào trong thế gian. Họ sống an trú trong cái tánh của mình, Bồ-đề. Họ mặc định, họ không tháp miếu, không pháp tự tại. Họ sự an trú trong cái tâm của họ và họ sửa chính bản thân. Họ thấy tánh là một chuyện, nhưng cái tâm phàm của họ... chứ không phải thấy tánh là tịnh hóa tâm phàm đâu.",
    "Thượng Hoàng: Thấy tánh đây là tâm đạo của họ đã thấy, họ đã thấy được con đường rốt ráo họ đi. Nhưng mà trở về cái thân này có phải còn tham sân si không? Thì những người đó phải thấy được cái tánh và bắt đầu về: À, đã thấy được, bắt đầu quay trở về, va chạm pháp sanh diệt để sửa cho rốt ráo, để cái tánh đó không bị mờ đi.",
    "Thượng Hoàng: Rõ chưa? Mà ta thấy ta chỉ cho các con thấy chỗ này, tự nhiên các con sẽ hiểu được người nào cúng.",
    "Thượng Hoàng: Thời này tham thiền, sơ đi sơ lại cũng bước vào... Cứ đừng có bận tâm. Con chỉ sửa cái tâm của con là được. Các con vận hành những cái pháp, vận dụng chuyện thời gian hạ. Các con cũng vậy, mượn năng lượng vũ trụ quy tụ vào. Cái người mà biết được vận dụng được thiên địa, người ta vận dụng cái linh khí của trời đất để nạp vào, để họ nuôi cơ thể, họ vận chuyển. Pháp này chỉ cho các con đạo tràng thôi.",
    "Thượng Hoàng: Nên các con hành được mà nhiều phước báu. Nhưng mình phải tiết chế dục vọng. Không phải dục vọng là cái xấu, đó là thiên địa đã sinh ra như vậy, nhưng mình người tu luyện mình tiết chế dục vọng. Không phải mình phóng... Chuyện vợ chồng phải có, đó là đạo. Đạo là phục vụ cho đời sống, mà nó phải thuận, thuận tự nhiên. Đúng và trúng vào.",
    "Thượng Hoàng: Đạo tràng bữa giờ thì có Ngọc Thiển là hăng hái...",
    "Đệ tử: Dạ, tụi con lúc nào cũng hướng về đạo tràng hết á.",
    "Thượng Hoàng: Chừng nào thấy nghèo rồi ta chuyển tài sản cho. Than nghèo hoài!",
    "Thượng Hoàng: Cố gắng lo cho đạo tràng. Các con học đạo, có cái gì cho ta? Các con nghĩ các con có gì cho ta không? Đâu phải cho mới là cho. Đó, hai đứa này có cái gì cho không? Hay là con vác đi cho?",
    "Đệ tử: Dạ, chúng con chỉ biết tri ân và vâng lời tu tập thôi ạ.",
    "Thượng Hoàng: Ta đi các đền, thôi hai chữ vui sự. Hồi nãy chỗ hồi nãy có nhắc các con... cái đó là cái đúng. Sắp tới thời kỳ sắp tới loạn, các con không nên an phận... không nên làm việc lớn, an phận tu tập. Còn làm cái gì tay đàng hoàng thì sự... Cố gắng nhẫn nại, bước qua cũng có thay đổi cho các con. Còn đạo tràng ta cũng quan tâm...",
    "Thượng Hoàng: Đạo sư của các con là sủng các con sắp xếp an tâm. Còn có cái phần tà, tất nhiên thời này hỗn độn. Các con làm lợi lạc cho chúng sanh, các con phải chịu cái phần nghiệp gánh cho chúng sanh. Nhưng ta nói các con đừng nghĩ tới nó. Kệ nó! Nó có đâm mình, nó có làm... Ta đến với chúng sanh bằng khởi cái từ, các con không để cho nó, các con ít chiêu cảm. Cái tầng năng lượng trong vũ trụ tùy theo sự chiêu cảm. Chúng sanh chiêu cảm từ, chiêu cảm sự hộ trì của chư Phật. Các con khởi những tham sân si là các con chiêu cảm tà ma quỷ dữ, nó đi như vậy. Các con đã hiểu được điều đó, kệ nó. Nó đâm kệ nó, ta cũng an tâm lo đạo tràng.",
    "Thượng Hoàng: Thôi, ta cũng có đôi lời nhắc nhở các con, chia sẻ một chút. Các con tu tập hoan hỷ. Tịnh Bảo nhiều bí kiếp lắm mà không chịu chia sẻ cho các con.",
    "Tịnh Bảo: Trời ơi, con có bí kíp gì đâu Thượng Hoàng ơi! Tụi con có gì chia sẻ hết trơn à.",
    "Thượng Hoàng: Bởi vậy các con cố gắng trợ cho các hành đệ tử. Ta thấy các con nên trợ cho Bảo Vương trong việc này. Cha mẹ già cả trăm tuổi, muốn trợ cái tâm cho nó, định hướng cho nó trọn, làm môi trường của tín chúng. Đạo tràng là nơi đắp ấm. Liền bước tới hưởng cái âm thôi cũng mệt, rồi về nhà ba mẹ già... Các con dùng cái tâm để trợ cho mọi người. Nói vậy chứ cũng là... Đứa sau Thiện Dung, đứa sau này tâm đạo chưa bằng, nó đã trải qua những sóng gió, nó đã nuôi được những cái... ban đầu tiên cũng vậy. Thân nữ, cha mẹ già, nên cũng khó khăn. Hãy nhìn những cái tu của họ. Còn Thiện Dung, đệ tử và những đệ tử khác, người ta cũng có cái tâm, nhưng mà đó là tâm sơ khởi. Tâm sơ khởi ta cũng tán thán, không phải là không tán thán, nhưng mà người bước đi trong đạo nó phải trải qua ngày tháng dài, ta vẫn giữ tâm cầu đạo, cái đó mới là cái gốc. Còn giống như nhung...",
    "Thượng Hoàng: Nhưng mà cũng là một cái phương tiện để chuyển hóa nó từ từ, để nó hiểu rõ tu thế nào. Kể cả Thiện Nữ, Thiện Nữ là được cái phước nó lớn. Từ đó phước nó vận vào làm những cái việc Phật sự. Phải gặp biến cố thì mới sáng mắt ra. Nhưng thực ra Thiện Nữ cũng là người có chánh kiến. Sau này đối trước các hàng đệ tử, muốn làm Phật sự, các con phải tôn ti trật tự trước cho các hàng. Không phải thấy Thiện Nữ, Thiện Dung hoặc là những đệ tử khác họ có sự năng nổ, xốc vác trong đạo tràng mà mình phải thứ tự, tỷ muội trong đạo tràng. Bảo Vương ngồi xuống để tôn trọng những thế hệ trước của họ. Tại vì cái người đi sau làm sao họ hay, họ giỏi, mang cái tinh thần ở đời, họ nghĩ cống hiến nhiều sẽ được nhiều. Cái cống hiến đó là cái phước của họ, còn những người âm thầm người ta làm còn lớn hơn. Nên mình để trong đạo tràng không có tình trạng so bì, phân bì. Các con muốn làm những việc lớn của đạo tràng, các con phải hỏi xin phép. Đừng để cho nó không có bị gọi là bản năng, cảm thấy những người có tiền, những người làm được việc rồi coi trọng... Không! Con phải hiểu, cái dung hòa, cái bình đẳng nhất nhưng mà thứ tự tôn ti. Nhớ nghe chưa! Xử lý cho khéo.",
    "Thượng Hoàng: Thôi, có chút việc, ta nói rồi, cố gắng. Mè nheo đó! Bữa nay sinh tiền...",
    "Thượng Hoàng: Khổ mới tu, đầy đủ quá khó tu.",
    "Thượng Hoàng: Yên tâm đi, kể cả ta với các ngài rất là muốn cho các con. Nhưng nó phải thuận theo nhân quả, phước nghiệp của mỗi người đặt để. Chứ bản thân ta cho la bát thôi, nó phải đúng nguyên trình, không phải đơn giản. Nhưng mà cái phước các con lo phụng sự Tam Bảo thì các con không sợ đói. Từ từ rồi nó sẽ đến, con thả lỏng.",
    "Đệ tử: Dạ, tụi con cứ lo là nhận cái cục từ từ tới trễ quá, tới năm cuối cùng mới tới thì nguy.",
    "Thượng Hoàng: Khi cái người họ đã đầy đủ, họ không cần vật chất nữa. Các con ví dụ các con ăn, thấy cái gì hay, các con mua về ăn chia sẻ là cái việc chỉ có những người thiếu thốn vật chất... Thôi, khổ mới tu, đầy đủ quá khó tu. Ta chỉ lo vấn đề của chúng sanh thôi, lấy cái khó tiền tài lo cho chúng sanh.",
    "Thượng Hoàng: Ta thấy bữa giờ trong đầu của Tịnh Bảo nó nghĩ phương tiện đi lại, phương tiện đi xe... Nó chả có biết gì đâu. Cứ từ từ nó tới. Thôi cho nó đi, để ông bà lo. Cái này là phước của ông bà. Mỗi các con đều có cái phần kiến thức của ông bà lịch sử phân chia. Ta có ký sắc lệnh đưa xuống trước, sắc của ta đưa xuống cũng phải qua các vị đầy đủ, chứ không phải muốn là cho. Nó phải có ban bệ.",
    "Thượng Hoàng: Thôi, muộn rồi. Ta chào các con nghe.",
    "Tịnh Bảo: Dạ, chúng con xin cung tiễn Thượng Hoàng quy vị.",
    "Đồng thanh trì chú: Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha. Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha. Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha. Cúng tiễn Thượng Hoàng quy vị."
]

# ==============================================================================
# 3. PHÁP THOẠI MẬT TÔNG LIỀN MẠCH 261127_214655 (ESSAY / LIỀN MẠCH, BỎ NHÂN XƯNG)
# ==============================================================================
TITLE_1_SEAMLESS = "KHAI THỊ TÂM LINH VÀ PHÁP HÀNH MẬT TÔNG: TỪ NGUYỆN LỰC CHUYỂN HÓA NGHIỆP LỰC ĐẾN HÀNH TRÌ THÂN TÂM THANH TỊNH"
SUB_1_SEAMLESS = "(Chuyên luận đúc kết tinh hoa pháp thoại Mật tông ngày 27/11/2026 — Bản liền mạch hệ thống hóa)"

TEXT_1_SEAMLESS_PARAGRAPHS = [
    "I. HẠNH NGUYỆN XẢ LY VÀ TÂM BÌNH ĐẲNG TRONG ĐỜI SỐNG TU HỌC",
    "Bước vào cửa đạo, người hành giả phát khởi hạnh nguyện Bồ-đề đi vào đời tu tập thì dù cảnh duyên biến dịch, dù việc làm thành tựu hay chưa thành tựu, phước đức nơi tự tâm vẫn tròn đầy viên mãn. Phước đức chân thật không nằm ở số lượng công việc hoàn thành hay sự tán thán của thế gian, mà an định nơi tâm xả ly và chí nguyện phụng sự không thối chuyển.",
    "Giữa cõi trần huyễn hóa, gặp được bạn đồng tu cùng chung chí hướng, cùng đi trên một con đường chánh pháp, cùng phát nguyện vì sự hưng long của Tam Bảo là nhân duyên hy hữu nhiều đời nhiều kiếp. Trong đời sống chung, nếu khởi tâm phàm phu hẹp hòi, so đo tập khí, chấp nhặt lỗi lầm của nhau thì tự làm tổn hại đạo hạnh. Người tu cần học hạnh khiêm hạ, bao dung, xem tập khí của bạn đồng tu là tấm gương phản chiếu để tự răn mình; biết nâng đỡ, chở che và xả ly mọi dính mắc để giữ gìn đạo tình thanh tịnh.",

    "II. QUÁN CHIẾU NỘI TÂM TRƯỚC SỰ NHIỄU ĐỘNG CỦA CẢNH GIỚI VÀ NGHIỆP PHÀM",
    "Trên tiến trình công phu, bất kỳ hành giả nào cũng phải đối diện với sự trổ sanh của nghiệp phàm và tập khí vô thỉ. Đặc biệt, khi dấn thân vào các Phật sự cầu siêu, khai thị hoặc tiếp xúc với cõi giới u linh, các nguồn năng lượng âm trược, hương linh chưa siêu thoát có thể nương gá, gây xáo trộn tâm tánh, dấy khởi cảm giác bứt rứt, cáu gắt và bất an.",
    "Những lúc tâm thức dao động, người tu không được hướng ngoại tìm cầu hay oán trách tha nhân, mà phải lập tức phản quan tự kỷ, định tâm quán chiếu. Phải tự soi rọi: vì duyên cớ gì ngọn lửa sân si bùng phát, hành xử của mình đã tương ưng với chánh pháp hay chưa? Bằng cái tâm bình thản, tự tại và chánh niệm thức tỉnh, mọi bức bách của nghiệp chướng và sự nhiễu loạn vô hình đều tự khắc tiêu dung.",

    "III. NỀN TẢNG TU TẬP: KHỞI TỪ NỘI BỘ VÀ GIA ĐÌNH TRƯỚC KHI BƯỚC RA XÃ HỘI",
    "Đạo tràng là trường thử thách đầu tiên của người học Phật. Nếu đối với huynh đệ đồng tu dưới một mái nhà mà lòng còn phân biệt, ngăn cách, không thể hòa hợp, thương yêu thì mọi hạnh nguyện cứu độ chúng sanh ngoài xã hội chỉ là lời nói suông. Tu tập phải có thứ lớp: trước hết phải nhiếp phục bản thân, kiến tạo sự an vui hòa thuận trong gia đình và đạo tràng, rồi từ nền tảng vững chắc đó mới dấn thân phụng sự tha nhân.",
    "Gia trạch nơi hành giả cư ngụ cũng cần được tịnh hóa định kỳ. Bằng việc trì niệm chân ngôn, quán tưởng chữ Vạn hoặc cổ tự Kim Cang trấn giữ bốn phương tám hướng từ hư không giáng hạ, hành giả thiết lập kết giới thanh tịnh, bảo hộ bổn mạng và chuyển hóa không gian sống thành đạo tràng thanh tịnh, ngăn ngừa uế khí và sự xâm nhập của các thế lực âm tà.",

    "IV. TINH THẦN TRI ÂN VÀ BÁO ÂN TRONG NGÀY TẠ PHÁP TÔN SƯ",
    "Lễ vía Tôn Sư và ngày khánh đản Đức Từ Phụ A Di Đà là thời khắc thiêng liêng để toàn thể đạo tràng quy tụ, tổng kết một năm tu học và dâng lời tạ pháp lên Tam Bảo, Tôn Sư cùng chư vị Bồ Tát, Hộ Pháp. Tinh thần của ngày lễ tạ pháp không nằm ở mâm cao cỗ đầy hay sự phô trương hình thức, mà cốt tủy ở tấm lòng tri ân sâu sắc, sự trang nghiêm tề chỉnh và ý thức tôn quý giáo pháp.",
    "Giáo pháp là bảo vật xuất thế gian, không phải điều dễ dàng có được nếu không có sự truyền trao của bậc Thầy và sự gia trì của mười phương chư Phật. Trước mỗi đại lễ, đạo tràng thường gặp phải những chướng duyên thử thách tâm lực; đây chính là lúc hành giả cần giữ vững định tâm, dĩ đại cục vi trọng, trên thuận dưới hòa, chuyển hóa mọi nghịch cảnh thành phương tiện thăng tiến đạo nghiệp.",

    "V. SỰ CẨN TRỌNG TRONG PHẬT SỰ KHAI THỊ VÀ CẦU SIÊU TẠI NGHĨA TRANG",
    "Hạnh nguyện cứu bạt chúng sanh nơi cõi u minh, viếng thăm và khai thị tại các nghĩa trang là nghĩa cử từ bi cao đẹp. Tuy nhiên, khi đi vào những vùng năng lượng âm khí đậm đặc, hành giả tất yếu phải gánh chịu một phần nghiệp lực và trược khí của chúng sanh sở tại. Do đó, việc tham gia Phật sự này đòi hỏi sự trạch pháp nghiêm ngặt, tùy thuộc vào định lực và thể trạng của từng người.",
    "Những người có thể chất nhạy âm, thần khí suy yếu không nên trực tiếp đến những nơi chốn này để tránh bị tổn hao nguyên khí. Các chuyến đi cần được tổ chức chừng mực, có sự dẫn dắt và sắp đặt của bậc Thầy đạo hạnh. Khi đi làm Phật sự trở về, hành giả cần thực hiện các nghi thức xông hương tẩy trược, trình báo và thỉnh nguyện chư vị Hộ Pháp, Long Thiên tiếp dẫn hương linh quy y Tam Bảo, giữ gìn thân tâm luôn thanh tịnh.",

    "VI. NGUY CƠ TỰ MÃN TRONG THUẬN CẢNH VÀ NGHỊ LỰC VƯỢT QUA NGHỊCH CẢNH",
    "Trong lộ trình tu học, thuận cảnh tiềm ẩn hiểm họa suy đồi lớn hơn nhiều so với nghịch cảnh. Nghịch cảnh tuy gian truân nhưng là ngọn lửa thử vàng, tôi luyện ý chí kiên cường và thúc đẩy tâm cầu đạo. Ngược lại, khi hoàn cảnh sống quá đỗi an yên, bình lặng, phước báu đầy đủ, hành giả rất dễ rơi vào tâm thế lười biếng, buông lung, ngộ nhận về đạo lực của mình và ngủ quên trong sự hưởng thụ vô vi.",
    "Càng ở trong cảnh duyên thuận lợi, hành giả càng phải gia tăng công phu quán chiếu vô thường, khổ, không, vô ngã. Đừng để sự bình lặng của đời sống làm mai một chí nguyện giải thoát. Tu vi chân thật không đo bằng năm tháng an nhàn mà thể hiện ở năng lực sở ngộ, sự điều phục thân - khẩu - ý và khả năng thản nhiên đối diện khi giông bão bất ngờ ập tới.",

    "VII. LẤY NGUYỆN LỰC ĐẬP TAN NGHIỆP LỰC ĐỂ ĐIỀU PHỤC THÂN - KHẨU - Ý",
    "Nghiệp lực tích lũy qua vô lượng kiếp dù có trùng điệp, nặng nề như núi Tu-di cũng không thể sánh bằng sức mạnh của đại nguyện Bồ-đề. Hành giả tu Mật thừa phải lấy nguyện lực kiên cố làm kim chỉ nam, dùng ý chí sắt đá để đập tan xích xiềng của nghiệp chướng và tập khí phàm phu.",
    "Nguyện lực ấy được biểu hiện cụ thể qua việc nghiêm cẩn giữ gìn khẩu nghiệp: nói lời từ ái, hòa nhã, lợi mình lợi người; tuyệt đối tránh xa thị phi, gièm pha, lôi kéo phe nhóm. Mỗi lời nói phát ra phải là giọt nước cam lộ xoa dịu nỗi đau của tha nhân, nuôi dưỡng hạt giống bồ-đề trong lòng đại chúng.",

    "VIII. CÔNG ĐỨC PHỤNG SỰ ÂM THẦM VÀ LÒNG HIẾU KÍNH CỬU HUYỀN THẤT TỔ",
    "Cổ đức dạy: 'Lễ lạy trăm vị Phật không bằng chăm lo phụng dưỡng cha mẹ hiện tiền'. Mười phương chư Phật xuất hiện nơi đời cũng từ nền tảng cội nguồn hiếu đạo. Phước báu lớn nhất của đời người bắt nguồn từ công ơn sanh thành dưỡng dục của cha mẹ và phúc ấm của Cửu Huyền Thất Tổ. Người tu hành trước hết phải chu toàn đạo hiếu từ những cử chỉ chăm sóc nhỏ nhặt, tinh tế trong sinh hoạt thường nhật, không để đấng sanh thành phải thiếu thốn tình thương và sự tôn kính.",
    "Nơi đạo tràng Tam Bảo, công đức chân thật thuộc về những ai tự nguyện đảm nhận những phần việc thấp bé, thầm lặng nhất: quét dọn, lau chùi bàn thờ, chăm lo nhang đèn, phục vụ đại chúng mà không màng danh vị. Người muốn đứng ở vị trí cao của đạo hạnh phải khởi đầu từ việc hạ mình xuống nơi thấp nhất. Tinh thần phụng sự vô ngã, tự giác ấy chính là pháp môn bào mòn bản ngã hữu hiệu nhất, được chư Phật mười phương đồng thanh ấn chứng.",

    "IX. BẢO TỒN VÀ BỒI DƯỠNG DƯƠNG KHÍ: PHÁP HÀNH NẠP THẦN ĐIỂN CHUYỂN HÓA KHÍ HUYẾT",
    "Thân thể vật lý là chiếc bè quý báu chở linh hồn vượt qua biển khổ sanh tử. Không có một thân thể tráng kiện, hành giả khó lòng đạt được tu vi thâm sâu. Trong cơ thể dung chứa hàng triệu tế bào cùng vô số linh căn, chủng tử nương gá; hành giả phải lấy lòng từ bi rải đều khắp châu thân, đồng thời vận dụng thần điển chư Phật để tịnh hóa kinh mạch.",
    "Người ăn chay trường hoặc tiếp xúc nhiều với việc âm thường dễ bị suy giảm dương khí, nhiễm âm hàn trược khí dẫn đến mệt mỏi, bệnh tật. Do đó, việc phối hợp công phu trì niệm với pháp hành nạp điển, vận hành hỏa hầu chạy dọc tủy sống là phương pháp then chốt để trục xuất hàn khí, khôi phục dương khí, đưa tinh - khí - thần quy tụ về tam hoa tụ đỉnh. Cùng với việc luyện khí, hành giả cần vận động thể chất, kéo giãn gân cốt và bổ sung dinh dưỡng hợp lý để thân tâm luôn trong trạng thái khang kiện, tráng thọ.",

    "X. NGUYÊN TẮC TRUNG ĐẠO TRONG GIẢI QUYẾT DUYÊN NỢ VỢ CHỒNG VÀ GIA ĐẠO",
    "Mối quan hệ phu thê nơi cõi thế gian chính là một đề thi nghiệp duyên lớn của người hành giả. Đứng trước những xung đột, bất đồng gia đạo, người tu phải an trụ nơi tinh thần Trung Đạo: không thiên vị, không chỉ trích, không đứng về phe bên này để bài xích bên kia. Phải lấy đạo lý nhân quả và tình thương không vụ lợi để dung hòa, hóa giải mâu thuẫn.",
    "Giữ vững tinh thần trung đạo trong ứng xử đời thường giúp người tu không bị cuốn vào vòng xoáy ân oán thị phi, bảo tồn trọn vẹn giới đức và chuyển hóa ngôi nhà thế tục thành mái ấm thanh tịnh, hướng thiện cho muôn người noi theo."
]

# ==============================================================================
# 4. PHÁP THOẠI MẬT TÔNG LIỀN MẠCH 261127_223511 (ESSAY / LIỀN MẠCH, BỎ NHÂN XƯNG)
# ==============================================================================
TITLE_2_SEAMLESS = "KHAI THỊ MẬT PHÁP THIÊN ĐỊA DUNG THÔNG VÀ TÂM NGUYỆN AN TRỤ TỰ TÁNH"
SUB_2_SEAMLESS = "(Chuyên luận đúc kết tinh hoa pháp thoại Mật tông ngày 27/11/2026 — Bản liền mạch hệ thống hóa)"

TEXT_2_SEAMLESS_PARAGRAPHS = [
    "I. THIÊN ĐỊA HÒA NHẬP: BẢN THỂ VŨ TRỤ VÀ NĂNG LƯỢNG LINH KHÍ ĐẤT TRỜI",
    "Khi hoàng hôn buông xuống, vạn vật thu liễm về sự tĩnh lặng nguyên sơ. Đó là thời khắc màu nhiệm để tâm thức hành giả buông xả muôn duyên trần lụy, lắng đọng mọi vọng tưởng để hòa nhập vào dòng chảy vô tận của đất trời. Trời đất là bản thể bao la nuôi dưỡng muôn loài: muôn cõi thiên có thiên khí, muôn cõi địa có địa linh, và trong khoảng trời đất ấy, vạn vật đồng quy về một thể tánh duy nhất.",
    "Người hành trì Mật pháp tối thượng không tự giới hạn mình trong khuôn khổ chật hẹp của thân tứ đại, mà biết mượn linh khí vũ trụ để bồi bổ chân khí nội tại, mở rộng tâm thức tan rã vào hư không vô biên. Khi tự ngã hoàn toàn tiêu biến trong đại thể thiên địa, nguồn năng lượng thanh tịnh tối thắng sẽ tràn ngập thân tâm, khai mở định lực vô lượng.",

    "II. MẬT PHÁP TRÌ CHÚ VÀ DANH HIỆU: ĐỊNH LỰC NHẬP THẾ GIỚI TỊNH ĐỘ",
    "Phương pháp thù thắng nhất để thâm nhập chánh định Mật thừa là sự tương ưng giữa âm thanh chân ngôn, hồng danh chư Phật và bản thể tâm thức. Khi hành giả chuyên nhất trì tụng thần chú Chuẩn Đề: 'Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha' hoặc xưng niệm hồng danh các bậc Giác ngộ, tâm thức sẽ vượt qua ranh giới nhị nguyên để nhập vào cảnh giới Vô Ngại Ngã Định.",
    "Trì niệm một vị Phật, hành giả nhập trọn vẹn vào pháp thân và hạnh nguyện của vị Phật ấy; xưng danh Đức Địa Tạng thì tâm từ bi tiếp dẫn của Đức Địa Tạng liền hiển lộ nơi tự tâm. Mượn năng lượng dung thông của thiên địa để gia trì cho câu chú, hành giả kiến tạo cõi Tịnh Độ trang nghiêm ngay trong giây phút hiện tại, vượt thoát mọi ràng buộc của thế giới trần tục.",

    "III. NHẬN DIỆN VÀ CHUYỂN HÓA VỌNG NIỆM TRONG TÂM THỨC",
    "Cõi Ta-bà là một trường năng lượng hỗn tạp, nơi các luồng từ trường tiêu cực, tà niệm và vọng tưởng điên đảo không ngừng khuấy động tâm thức con người. Khi hành giả công phu thiền định, nếu định lực chưa đủ sâu dày, các tà niệm chớp nhoáng có thể thừa cơ xâm nhập, dẫn dắt tâm trí trôi dạt vào mê lộ tà kiến.",
    "Bí quyết chuyển hóa tà niệm nằm ở sự tỉnh thức nhạy bén: ngay khoảnh khắc vọng niệm khởi sanh, lập tức nhận diện 'Đây không phải chân tâm' và khởi phát chánh niệm kiên cố để chặt đứt dòng tương tục của mê mờ. Hành giả dồn toàn bộ tâm lực quy hướng về một cảnh giới tối thắng, thanh tịnh tuyệt đối, dùng sức mạnh của hồng danh và chân ngôn để quét sạch trược khí, thâu nhiếp năng lượng thuần khiết trở về nội tâm.",

    "IV. CHÂN TÁNH VÀ TÂM PHÀM: PHÂN BIỆT THỰC CHỨNG VỚI KIẾN TÁNH HÌNH THỨC",
    "Trong thời kỳ mạt pháp, không ít người lạm dụng ngôn từ thiền học, tự xưng 'kiến tánh', 'ngộ đạo', 'tức tâm tức Phật' nhưng đời sống thực tế vẫn ngập tràn tham - sân - si, sống buông tuồng và bất chấp nhân quả. Cần phải thấu suốt rằng: thấy tánh mới chỉ là nhận ra con đường sáng, nhận ra bản đồ giải thoát; nhưng từ khi nhận đường cho đến khi về tới đích là cả một quá trình gọt giũa gian nan.",
    "Bậc chân nhân thực chứng là người đạt đến trạng thái 'như như bất động', an trú tự tại nơi tự tánh Bồ-đề, không màng danh lợi thế gian, không đắm nhiễm hình thức tháp miếu chùa chiền bên ngoài. Nhận ra chân tánh rồi, hành giả càng phải dấn thân vào chốn bụi trần, đối diện với các pháp sanh diệt để mài giũa tâm phàm, tẩy trừ vi tế tập khí cho đến khi tánh giác tỏa sáng viên mãn.",

    "V. TIẾT CHẾ DỤC VỌNG VÀ VẬN HÀNH THUẬN THEO QUY LUẬT TỰ NHIÊN",
    "Dục vọng và cảm xúc vốn là những thuộc tính tự nhiên do sự vận hành của âm dương trời đất cấu thành trong thân thể sinh học. Bản thân dục vọng không phải là tội lỗi, nhưng sự buông lung, phóng túng theo dục vọng sẽ đốt cháy cội nguồn công đức và tiêu hao nguyên khí của người tu hành. Đạo không tách rời đời sống; đạo là sự phục vụ và nâng tầm đời sống thế gian theo chiều hướng thanh tịnh, hướng thiện.",
    "Hành giả Mật thừa phải có kỷ luật tự giác nghiêm ngặt, biết tiết chế dục vọng, điều hòa sinh hoạt gia đạo thuận theo tự nhiên và chuẩn mực luân thường đạo lý. Nhờ sự điều tiết chừng mực đó, tinh khí không bị thất thoát mà được chuyển hóa thành nguồn năng lượng thanh lương nuôi dưỡng trí tuệ và đạo lực.",

    "VI. TÂM THÁI ĐỐI VỚI VẬT CHẤT VÀ NGUY CƠ SUY ĐỒI KHI THIẾU TÂM TU",
    "Cổ nhân từng dạy: 'Khổ mới dễ tu, đầy đủ quá khó tu'. Nghèo khó, thiếu thốn thường thúc đẩy con người nhận thức sâu sắc về nỗi thống khổ của nhân sinh để tìm đường giải thoát; ngược lại, khi sống trong nhung lụa, tiện nghi đầy đủ, tâm phàm rất dễ sinh đắm nhiễm, kiêu mạn và đánh mất tâm cầu đạo ban sơ.",
    "Tài vật nơi thế gian chỉ là phương tiện tạm bợ để nuôi thân hành đạo và chia sẻ với những mảnh đời bất hạnh. Người có phước báu chân thật không bao giờ tích lũy của cải cho riêng mình mà luôn hướng tâm ban rải lợi lạc cho chúng sanh. Một khi tâm chí thành hướng về sự phụng sự Tam Bảo, phước báo tự nhiên sẽ vận hành tương ưng theo luật nhân quả mà không cần phải toan tính, lo âu về sự thiếu thốn vật chất.",

    "VII. TÔN TI TRẬT TỰ VÀ SỰ BÌNH ĐẲNG TRONG ĐẠO TRÀNG",
    "Trong tinh thần Phật giáo, tất cả chúng sanh đều bình đẳng về Phật tánh và khả năng giác ngộ; tuy nhiên, trong phương diện hành sự và sinh hoạt đạo tràng, trật tự tôn ti lớp lang là nguyên tắc bất di bất dịch để duy trì sự thanh tịnh và hòa hợp của Tăng đoàn. Người đi sau dù có tài năng, tiền tài hay năng nổ xốc vác đến đâu cũng phải giữ lòng khiêm tốn, biết kính trên nhường dưới, tôn trọng các bậc tiền bối đi trước.",
    "Đạo tràng không phải là một tổ chức doanh nghiệp thế tục để lấy sự đóng góp tiền bạc hay công sức ra so bì vị thế. Những người âm thầm, lặng lẽ cống hiến nơi góc khuất thường tích lũy công đức vô lượng mà mắt phàm khó lòng nhìn thấy. Giữ vững tinh thần tôn ti trật tự chính là bài học diệt trừ bản ngã kiêu căng, bảo đảm cho đạo tràng trường tồn và hưng thịnh.",

    "VIII. PHƯỚC ĐỨC VÔ LƯỢNG CỦA HẠNH NGUYỆN PHỤNG SỰ TAM BẢO",
    "Dấn thân cứu độ chúng sanh là con đường đầy rẫy chông gai, ma chướng. Khi làm Phật sự lợi lạc cho cõi u minh hay cõi người, hành giả không thể tránh khỏi việc chịu đựng sự va chạm, chống phá của các thế lực nghịch duyên. Nếu đối diện với nghịch cảnh bằng tâm sân hận, hành giả sẽ chiêu cảm ma cảnh và trược khí; nhưng nếu đối diện bằng tâm từ bi vô lượng, mọi chướng ngại đều trở thành nấc thang bồi đắp công đức Bồ-đề.",
    "Lòng từ bi chân thật phát khởi từ tâm nguyện cứu độ thuần khiết sẽ cộng hưởng với nguồn năng lượng gia trì tối thắng của chư Phật, chư Đại Bồ Tát và Long Thiên Hộ Pháp. Nhờ sự gia hộ mầu nhiệm đó, mọi kiếp nạn đều được chuyển hóa nhẹ nhàng, tâm đạo ngày càng kiên cố, viên thành sở nguyện độ sanh.",

    "IX. THẦN CHÚ CHUẨN ĐỀ VÀ SỰ HỘ TRÌ CỦA CHƯ PHẬT, THÁNH CHÚNG",
    "Thần chú Chuẩn Đề là tổng trì môn thù thắng của Mật giáo, dung chứa công đức và nguyện lực bất khả tư nghị của thất cu chi Phật mẫu. Khép lại mỗi thời khóa tu tập hay mỗi buổi pháp thoại, việc đồng thanh trì tụng mật chú Chuẩn Đề kết hợp với tâm chí thành cung tiễn chư vị Tôn thần, Thượng Hoàng quy vị là sự hoàn mãn của một chu trình tu học viên thông.",
    "Âm vang của chân ngôn Chuẩn Đề lan tỏa khắp mười phương pháp giới, phá tan màn đêm tăm tối của vô minh, tiêu trừ nghiệp chướng cho chúng sanh hữu tình và vô tình, đem lại sự an lạc, cát tường và giải thoát rốt ráo cho toàn thể muôn loài."
]

def main():
    base_out_27 = "TROLYTHIEN/13_CHUYEN_GHI_AM/Ket_qua/27.11"
    base_out_root = "TROLYTHIEN/13_CHUYEN_GHI_AM/Ket_qua"
    
    # 1. FILE 1 RAW
    docx_1_raw = os.path.join(base_out_27, "Thoai_261127_214655.docx")
    txt_1_raw = os.path.join(base_out_27, "Thoai_261127_214655.txt")
    create_formatted_docx(TITLE_1_RAW, SUB_1_RAW, TEXT_1_RAW_PARAGRAPHS, docx_1_raw, is_structured=False)
    save_text_file("\n\n".join(TEXT_1_RAW_PARAGRAPHS), txt_1_raw)
    
    # Also copy to root Ket_qua with original diacritic name
    create_formatted_docx(TITLE_1_RAW, SUB_1_RAW, TEXT_1_RAW_PARAGRAPHS, os.path.join(base_out_root, "Thoại 261127_214655.docx"), is_structured=False)
    save_text_file("\n\n".join(TEXT_1_RAW_PARAGRAPHS), os.path.join(base_out_root, "Thoại 261127_214655.txt"))

    # 2. FILE 2 RAW
    docx_2_raw = os.path.join(base_out_27, "Thoai_261127_223511.docx")
    txt_2_raw = os.path.join(base_out_27, "Thoai_261127_223511.txt")
    create_formatted_docx(TITLE_2_RAW, SUB_2_RAW, TEXT_2_RAW_PARAGRAPHS, docx_2_raw, is_structured=False)
    save_text_file("\n\n".join(TEXT_2_RAW_PARAGRAPHS), txt_2_raw)
    
    create_formatted_docx(TITLE_2_RAW, SUB_2_RAW, TEXT_2_RAW_PARAGRAPHS, os.path.join(base_out_root, "Thoại 261127_223511.docx"), is_structured=False)
    save_text_file("\n\n".join(TEXT_2_RAW_PARAGRAPHS), os.path.join(base_out_root, "Thoại 261127_223511.txt"))

    # 3. FILE 1 SEAMLESS (LIỀN MẠCH)
    docx_1_seamless = os.path.join(base_out_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.docx")
    txt_1_seamless = os.path.join(base_out_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.txt")
    create_formatted_docx(TITLE_1_SEAMLESS, SUB_1_SEAMLESS, TEXT_1_SEAMLESS_PARAGRAPHS, docx_1_seamless, is_structured=True)
    save_text_file("\n\n".join(TEXT_1_SEAMLESS_PARAGRAPHS), txt_1_seamless)
    
    create_formatted_docx(TITLE_1_SEAMLESS, SUB_1_SEAMLESS, TEXT_1_SEAMLESS_PARAGRAPHS, os.path.join(base_out_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.docx"), is_structured=True)
    save_text_file("\n\n".join(TEXT_1_SEAMLESS_PARAGRAPHS), os.path.join(base_out_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.txt"))

    # 4. FILE 2 SEAMLESS (LIỀN MẠCH)
    docx_2_seamless = os.path.join(base_out_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.docx")
    txt_2_seamless = os.path.join(base_out_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.txt")
    create_formatted_docx(TITLE_2_SEAMLESS, SUB_2_SEAMLESS, TEXT_2_SEAMLESS_PARAGRAPHS, docx_2_seamless, is_structured=True)
    save_text_file("\n\n".join(TEXT_2_SEAMLESS_PARAGRAPHS), txt_2_seamless)
    
    create_formatted_docx(TITLE_2_SEAMLESS, SUB_2_SEAMLESS, TEXT_2_SEAMLESS_PARAGRAPHS, os.path.join(base_out_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.docx"), is_structured=True)
    save_text_file("\n\n".join(TEXT_2_SEAMLESS_PARAGRAPHS), os.path.join(base_out_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.txt"))

    print("\n>>> TẤT CẢ 4 NHÓM FILE ĐÃ XUẤT THÀNH CÔNG VÀO Ket_qua/27.11/ VÀ Ket_qua/ <<<")

if __name__ == '__main__':
    main()
