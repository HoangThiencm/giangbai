# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from process_audio_transcripts import create_formatted_docx, save_text_file

# ==============================================================================
# 1. NGUYÊN VĂN CHUẨN XÁC: THOẠI 261127_214655 (48:00)
# ==============================================================================
TITLE_1_RAW = "BẢN BÓC TÁCH NỘI DUNG GHI ÂM KHAI THỊ TÂM LINH & MẬT TÔNG"
SUB_1_RAW = "(Nguồn: Thoại 261127_214655.m4a — Thời lượng: 48:00 — Bóc tách chi tiết từng phân đoạn)"

RAW_1 = [
    "[00:00] Sư Phụ: Mang cái hạnh nguyện độ cho chúng sanh. Mà mang cái hạnh nguyện đó, làm mà không làm, cái phước nó đầy, nó đủ tất cả con.",

    "[00:25] Sư Phụ: Giữa hai người, hai con ở chung một nhà, hai con phải cố gắng biết thương yêu nhau. Không dễ kiếm một cái người chung mà cùng để tu tập, đi trên một con đường mà cùng đồng tâm khởi một pháp. Đừng khởi những cái tâm phàm của mình ở trong đó. Phải biết nâng đỡ, khi một trong hai người có những tập khí thì phải biết nâng đỡ, không có dính mắc vào nhau, mà xả ly, học cái hạnh xả ly.",

    "[01:07] Sư Phụ: Mỗi ai trên con đường tu cũng phải trổ ra cái nghiệp phàm của mình, đôi khi những cái tâm chấp... Rồi chưa nói những khi mà các con đi đâu đó, cũng có những hương linh chúng sanh họ gá vào, về cũng làm phá cái thân của mình. Kể cả hai con luôn chứ không phải một người.",

    "[01:30] Sư Phụ: Thì mình biết mình không được như vậy, mình định tĩnh lại cái tâm của mình. Tỉnh cái tâm coi xem mình hành xử vậy có đúng không. Coi nó... tại sao mình khởi ra như vậy, vì sao. Phải tỉnh cái tâm lại. Mình bất cứ cái chuyện gì, phải quán chiếu mình. Tại vì nó sẽ phá từ trong những mối quan hệ của mình. Nên mình định cái tâm bình tĩnh lại, quán chiếu với cái tâm hoan hỷ, thì đặng, thì các con vượt qua được.",

    "[02:18] Sư Phụ: Nhớ nha con. Đi càng dài, tu càng sâu thì càng thử thách. Thử thách trong huynh đệ với nhau, coi ứng xử ra sao. Tại sao lo cho chúng sanh ngoài được, còn trong huynh đệ mình thì lại... rõ không con? Đôi khi mình nghĩ lo cho chúng sanh nhiều quá, nhưng việc nhà mình lại quên đi. Hiểu không con? Mình phải tu từ trong cái nhà, huynh đệ mình trong đạo tràng mình trước, rồi mới đưa bước ra ngoài cho chúng sanh. Từng bước, từng bước một con nha.",

    "[03:17] Sư Phụ: Cầm cái chuông, rút cho Ngọc Liên giùm Thầy. Ngọc Liên từ nay về sau những việc Phật sự không nên đi nữa con nhé.",

    "[03:54] Sư Phụ: Tập trung tư tưởng. Tập trung tư tưởng vào. (Tiếng chuông ngân dài).",

    "[04:53] Sư Phụ: Rồi. Trì danh hiệu Dược Sư chín biến [không rõ tiếng]. Ngọc Liên tự trì.",

    "[05:13] Ngọc Liên (niệm 9 biến): Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật. Nam Mô Dược Sư Lưu Ly Quang Vương Phật.",

    "[05:38] Sư Phụ: Buông tay.",

    "[05:52] Sư Phụ: Nhà của con gần phía sau lưng đạo tràng, nó giáp đạo tràng không à. Mỗi lần chúng sanh về á, mình phải xong hết... trước khi tối ngủ mình phải kiểm tra cái nhà của mình...",

    "[06:14] Đệ tử nam: Cửa nẻo...",

    "[06:17] Sư Phụ: Mình phải dùng pháp để mà trấn cái nhà. Mỗi lần mình tu, mình cứ ngồi hành pháp, quán Cửu Tự trấn cái nhà của mình. Tại sao có pháp mà lại không hành?",

    "[06:40] Đệ tử nam: Dùng chữ Vạn...",

    "[06:43] Sư Phụ: Mình phải ấn trấn cái nhà của mình tại đó, khu đất của mình tại đó. Khu đất của con nó không có liên quan gì tới đạo tràng hết. Hiểu chưa? Nên mỗi lần mình tu tại gia đạo của mình, dùng cái pháp của mình mà hành trì, trấn cái ngôi nhà của mình, trấn từ trên không trung trấn xuống.",

    "[07:17] Đệ tử nam: Tôn Sư, dùng chữ Vạn có trấn được không ạ?",

    "[07:20] Sư Phụ: Được. Hôm nay Tôn Sư không có [không rõ tiếng]. Đúng rồi. Quán Cửu Tự dập xuống tại ngôi nhà của mình. Nhà mình to bao nhiêu mình quán cái chữ nó xuống. Nguyên khu đất mình dài vậy thì mình trấn hết khu đất. Mình tu tập mình phải giữ được bổn mạng của ngôi nhà của mình.",

    "[08:09] Sư Phụ: Các con không có dụng ý, dụng tâm. Rồi khi các con tu tập thì các con mai một đi cái chuyện công hạnh của mình. Nên mình phải tinh ý chút.",

    "[08:28] Sư Phụ: Thứ hai, các con được cái duyên về đạo tràng, sát đạo tràng để tu. Cũng thuận cái duyên ông bà Cửu Huyền trợ, thuận cái duyên cha mẹ hiện tiền trợ cho mình. Các con không cần phải lo lắng gì. Các con dùng cái tâm ý hằng ngày để quan tâm ông bà. Hiểu ý Thầy không? Đừng để ông bà cô đơn. Họ không cần các con phải lớn lao đâu. Cũng nhỏ nhặt, tinh ý trong cuộc sống hằng ngày, các con quan tâm. Đó là trách nhiệm của các con. Mình làm cái gì đầu tiên mình phải nghĩ cha mẹ mình đầu tiên. Cha mẹ mình không có thiếu ăn, không thiếu vật chất, thiếu cái tình thương của các con. Rõ không? Mình làm những cái việc nhỏ nhặt trong cuộc sống... Mình được ngày hôm nay là do cha mẹ, phước của cha mẹ, phước ông bà. Nên các con soi xét lại. Tại sao Tịnh Bảo hay nói quơ quơ vậy, các con phải tinh ý chứ, các con không có nhận ra điều đó.",

    "[10:03] Sư Phụ: Rồi, sắp tới lễ vía Tôn Sư. Tới đó các con cuối tuần này thông tri cho các đệ tử, để chúng nó sắp xếp về làm lễ quán đảnh. Cũng giống như mọi năm thôi, sẽ có cái lễ tạ pháp trong một năm đã hành và tu cái pháp này. Tạ Tôn Sư đầu tiên, tạ các Ngài, tạ ơn trên cha mẹ.",

    "[10:52] Sư Phụ: Mình phải làm tổ chức sao cho các đệ tử nó nhìn thấy và nó trân quý cái pháp. Pháp rất trân quý chứ không phải muốn là được. Cái này con phải xoay xở, sắp xếp, cái buổi lễ làm sao không cần phải lớn gì đâu, mà có ý nghĩa.",

    "[11:30] Sư Phụ: Rồi cũng chuẩn bị hoa quả trái cây. Cũng sẽ có chướng ngại chút, làm gì cũng có chướng ngại. Nên sắp xếp làm sao cho trên thuận dưới hòa. Từ đây tới đó, tâm phải thanh tịnh, phải nghĩ tới việc lớn. Có chướng ngại, sân si gì cũng phải định cái tâm lại. Có bực dọc cái gì cũng phải nghĩ tới việc lớn. Rõ chưa?",

    "[12:15] Sư Phụ: Ta nghe Tịnh Bảo cũng có trình với Sư Phụ Hư Không, cũng muốn cúng các nơi nghĩa trang. Phát cái tâm đó rất tốt. Nhưng khi đi phải soi xét người nào nên đi và người nào không. Người nào nhạy âm quá thì để ở nhà. Tất nhiên làm những cái việc đó cũng là lợi lạc cho chúng sanh. Nhưng khi đi làm lợi lạc chúng sanh cũng phải gánh ba phần nghiệp của chúng sanh. Thì một tháng đi một lần thôi. Khi đi thì cứ trình để cho Sư Phụ sắp xếp.",

    "[13:18] Sư Phụ: Còn những người tại đạo tràng cố gắng tu tập, chuyển hóa. Bây giờ đạo tràng một tay Sư Phụ cũng lo lắng, sắp xếp ổn hết, nên nó cũng thuận cái duyên. Nhưng mà ta nhắc nhở lại, đôi khi thuận quá các con quên đi cái tâm tu của mình. Cái thuận nó còn ghê gớm hơn cái nghịch cảnh. Nghịch cảnh ta còn biết phấn đấu, còn nhìn để đạt được cái thành. Nhưng khi cái thuận lợi là không biết cái gì cả. Nên tự soi xét cái chỗ đó.",

    "[14:15] Sư Phụ: Hằng ngày tu tập phải quán chiếu tham sân si của mình ra sao. Mình được ngày hôm nay để tu an yên, bình lặng, thì mình càng bình lặng thì mình càng soi trong chính mình càng thấu. Càng thấu rõ được bản chất của vô thường, khổ và vô ngã. Khi thấu rồi thì mình nhìn thấy bản thân mình mượn cái thân này còn phải... thân, khẩu, ý của mình có thiết liệu chưa? Cái hạnh của mình nó trau dồi lớn chưa? Đừng để những cái an yên, cái bình lặng quên mất đi sự cố gắng trong chính mình. Phải tự soi xét. Nhắc nhở mình thế giới này là huyễn.",

    "[15:20] Sư Phụ: Nên cố gắng soi xét hằng ngày. Ngoài vấn đề cầu siêu cho chúng sanh, còn phải trau dồi cái hạnh của chính mình. Cái đó mới là cái mục đích chính để ta giải thoát trong trí tuệ. An yên bình lặng là để chúng ta cố gắng tham thiền, ngộ đạo. Ngộ những gì, thấu những gì, sửa những gì. Chứ không phải thuận bình lặng an yên hoài chúng ta không thấy được trong chính mình. Cái này ta nhắc nhở, khai thị cho các con không phải bị dính trong cái thuận.",

    "[16:20] Sư Phụ: Càng thuận, càng bình lặng thì chúng ta tu vi phải càng tiến lên, chậm mà chắc. Cái tu vi tiến ở đây là sự sở ngộ. Chúng ta chuyển hóa cái thân để điều phục cái tâm. Khi cảnh giới, nghịch cảnh tham, sân, si va chạm, ta lấy cái sự dụng công tu học tu vi của mình để thấy được đối diện bằng trí tuệ.",

    "[17:10] Sư Phụ: Nên mỗi các con phải tự lấy ý... Nghiệp lực dù có lớn bằng núi Tu Di cũng chẳng bằng nguyện lực. Phải lấy nguyện lực của mình đập tan nghiệp lực.",

    "[17:34] Sư Phụ: Giai đoạn này cố gắng nhờ cái thuận duyên để tu tập, cố gắng tham thiền ngộ đạo trong đây, để cái tinh khí thần càng ngày càng sáng, để hòa nhập hòa hợp với thiên địa. Để cho những linh căn, thiên hồn khác họ còn nhìn vào để họ tu. Chứ các con cứ tà tà, tà tà... Không phải tà tà như vậy mà đi đạt. Càng tu phải hiểu được đây là cái nhân duyên để mình đột phá trong tu vi, sở ngộ, trí tuệ. Tự quán chiếu. Chứ sống trong cái bình lặng, không thận trọng, ma nó kéo. Nên tự nhắc nhở mình người tu luôn luôn giữ được chánh niệm trong sự thức tỉnh của chính mình.",

    "[18:58] Sư Phụ: Nhắc các con đây cũng như nhắc các linh căn, thiên hồn, Hộ Pháp ở đây. Ơn trên, các Ngài, Ngài Hư Không, Sư Phụ Hư Không đã sắp xếp ổn định từ trong ra ngoài. Không phải nghĩ như vậy à là việc của các Ngài lo hết. Mình thấy được cái sự gia trì của các Ngài thì bản thân mình phải cố gắng, mình được cái phước các Ngài sắp xếp thì mình phải cố gắng một trăm phần trăm trong đó. Rồi làm sao cho đạo tràng, cho những chúng sanh, cho những cái xác mà mình gặp trong đó, và những nơi mà mình hộ trì, nó phải được thịnh vượng. Chứ không phải vì những điều đó mà à trên có các Ngài lo, gặp nạn thì tìm các Ngài. Không. Mình phải lấy cái phước của mình để chuyển hóa kiếp nạn sắp tới. Chứ khi gặp nạn rồi chạy về ôm chân Phật xin cầu. Màn này là màn nghiệp lực của chúng sanh trổ ra. Mỗi người phải tự chuyển hóa lấy linh hồn của mình. Phải bước lên một cái tầng cao, một cái bước vượt bậc.",

    "[20:42] Sư Phụ: Về các pháp hành của các con, con muốn hành pháp các con phải thưa thầy. Các con dạy các đệ tử đồ chúng, các con phải hơn như thế nên giữ chuẩn kỹ.",

    "[21:14] Sư Phụ: Lâu lâu ta sẽ lại nhắc, ta cũng quán chiếu nhìn thấy hằng ngày các con ở đây và ta nhắc nhở các con những cái chuyển hóa để cho nó được trọn. Để nhắc nhở vẫn còn trong tầm kiểm soát. Còn huynh đệ cũng phải biết chia sẻ, trau dồi công phu tu tập, cái tâm đừng để nó chai lì. Người học này học kia. Học đây không phải là để hơn thua, thể hiện. Học đây để sở ngộ nhiều cái. Và ta học những cái tinh hoa trong quá trình trao đổi sở ngộ để hiểu được cái ngã và sở học. Nên ta mong các con ở đây cũng cố gắng mình phải làm gương. Chỉ có mấy huynh đệ nhưng phải cố gắng tạo ra một cái sự bình lặng trong cái sự hỷ lạc thì chúng sanh nhìn vào họ sẽ noi theo.",

    "[23:45] Sư Phụ: Các con hãy đến đạo tràng Tam Bảo này, dành chút thời gian lâu lâu về phụ lau dọn, chăm nom bàn thờ Tam Bảo, chăm nom đạo tràng để mình thể hiện một cái tấm lòng. Việc này là việc chung của đạo tràng, không phải cho ai cả. Mình phải hiểu được cái sự tự giác trong chính bản thân. Đừng nghĩ à việc đó có người lo rồi. Không. Cái tinh thần hòa hợp vào để cho những người khác họ thấy được cái hạnh của mình. Mình càng tu cao, mình càng đi sâu mình phải làm những cái việc nhỏ nhặt để mình thấy mình nhỏ lại. Ta nói cái này các con nên hiểu.",

    "[25:00] Sư Phụ: Ai muốn cao, muốn ông này bà nọ kệ họ. Mình nhận mình là người thấp nhất để mình làm những cái việc thấp nhất. Từ những cái đó hành động vô tình là để cho bề trên ghi nhận. Các con muốn nhiếp độ chúng sanh, các con phải nhiếp độ các con xuống. Nên cái chỗ này phải học. Rất là nhỏ. Chăm từng cái, quét dọn, rót nước để mình thấy được cái ý nghĩa của đạo tràng. Các Ngài không cần, ông bà cũng không cần, nhưng mà cái cần là ở trước đó mình luôn làm. Giống như các con lễ lạy trăm Phật cũng không bằng chăm nom ông bà. Mười phương chư Phật cũng từ Cửu Huyền mà ra. Nên cái đó nó đúng đắn. Ta nhắc nhở chỗ này để các con còn thấy mình còn thiếu sót điều gì.",

    "[26:48] Sư Phụ: Nhắc vợ chồng Tịnh Đề: các con cũng không nên dính líu vào trong cái nghiệp duyên của vợ chồng. Đó là bài thi. Chỉ khuyên thôi. Gặp Tịnh Nhẫn thì khuyên cho nó, gặp Tịnh Đề cũng khuyên. Không đứng bên này cũng không đứng bên kia. Trung lập mà khuyên. Quay đạo, lấy đạo dung hòa vợ chồng. Các con cũng như vậy. Tránh thị phi, tránh lôi kéo để chỉ trích. Kể cả các hàng đệ tử hay huynh đệ. Người này người kia nói người này nói người kia, không. Kể cả công việc của chúng ta cũng vậy. Chúng ta lấy đạo chúng ta dung hòa, khuyên các con lấy cái đạo để hỷ xả. Nhớ nha, tập được đi. Các con áp dụng cái này vô cuộc sống các con không bị dính dáng vào những cái thị phi của người đời. Giữ được chính mình mà giữ được đạo đức của mình gọi là Trung Đạo. Nên làm. Các con trong tinh thần Trung Đạo của đạo Phật các con càng đi xa hơn.",

    "[28:38] Sư Phụ: Cái thứ hai nữa, ta mong các con biết yêu thương thân mình, quan tâm cái thân của mình nhiều nhiều chút. Trong cái thân của mình, không có cái thân này các con không tiến được tu vi cao đâu. Nhờ cái thân này các con mới hành pháp, tu tập, nhận điển để chuyển hóa. Các con phải biết quan tâm chăm sóc cái thân của mình. Trong thân của các con nó gồm có nhiều cái tế bào, gồm có nhiều oan gia trái chủ trong thân, những chúng sanh nương gá nơi mình. Các con phải dùng cái sự ấn điển của Phật pháp, cái năng lượng thanh tịnh để đưa xuống tất cả, đồng với cái tâm từ để lan tỏa khắp toàn thân, cơ thể chúng sanh. Đó là tịnh được cái cơ thể vật lý của mình. Có bất ổn thì mình cố gắng dùng những phương tiện của thế gian để mình bù đắp vào. Nuôi thân ở đây không phải để mình nuôi cái dục, mà mình nuôi thân ở đây để mình chuyển cái tâm của mình được vững. Thân ổn, tâm an.",

    "[30:40] Sư Phụ: Các con có gì trình ta không?",

    "[30:45] Đệ tử nam: Dạ thì... cho con hỏi. Mỗi năm hằng năm cái lễ vía của Tôn Sư thì đến ngày 17 tháng 11 thì cũng là cái lễ vía của Đức Từ Phụ. Thì mọi năm là chúng con được phép kết hợp chung vừa lễ vía Tôn Sư vừa lễ vía của ngài Đức Từ Phụ. Thì con không biết là năm nay tụi con có kết hợp chung hay là tách riêng ạ?",

    "[31:15] Sư Phụ: Nên kết hợp. Còn ngày 17 đó thì mong bá tánh tới đây tự làm, hoặc kết hợp làm. Cũng giống như mọi năm, những lễ vía của ai cũng đều gom vào. Kính ngưỡng cái hạnh của ngài.",

    "[31:50] Đệ tử nam: Dạ con hỏi thêm nữa là... Sư Phụ Hư Không Bảo Quang thì ngài cứ khuyên là giai đoạn này cứ không hành pháp mà chỉ có niệm Phật thôi. Thì bây giờ tụi con xin lại quay lại để hành pháp có được không ạ?",

    "[32:18] Sư Phụ: Thật nhưng ngài đã cho cái pháp này. Nhưng mà chính ta là người truyền cho các con. Pháp này Tịnh Bảo nó đã hành lâu rồi. Nó cũng xin cho huynh đệ. Tại vì pháp này hóa giải thân, tinh khí thần của mình. Ta thấy các con càng ngày càng xuống. Các con phải cố gắng tu tập, chuyển cái điển của mình. Phải lấy nhận được cái điển đó, niệm Phật nhưng phải nhận cái điển đó để nuôi cái cơ thể, chứ không phải nhận không. Các con như vậy các con mới chuyển cái xác của các con được. Các con đi làm việc âm nhiều, độ siêu nhiều mà các con không lấy cái điển để nuôi cái thân thì âm nó hành, nó lấy năng lượng của các con. Các con tu mười bữa, các con đi một bữa nó âm hết rồi.",

    "[33:48] Đệ tử nam: Dạ thì con xin truyền cái pháp này cho tụi con hành ạ.",

    "[34:05] Sư Phụ: Hôm qua Tịnh Bảo cũng có trình với Sư Phụ Hư Không nhưng mà ngài nói để ngài coi quán chiếu lại. Tại vì hai con còn có gia đình, cái pháp này nó không phù hợp với những người có gia đình. Nhưng mà sau một ngày ngài quán chiếu thì ngài cũng đồng ý cho hành. Ta cũng phải theo.",

    "[34:40] Đệ tử nữ: Dạ con kính trình Sư Phụ là thời gian qua... chúng con có gia đình có nhiều cái nghiệp của gia đình. Nên là chúng con không phải là không muốn tìm xin nhận pháp. Nhưng mà chúng con không thể cưỡng cầu tại vì khi chúng con còn có những cái nghiệp của gia đình mà chúng con không dám. Nay con nghe Sư Phụ nói là chúng con tha thiết xin được nhận pháp ạ.",

    "[35:00] Sư Phụ: Hôm qua Tịnh Bảo nói là ta khiến cho Tịnh Bảo nói, xem phản ứng của các con nó làm sao. Thôi được rồi, để ta sẽ truyền cho các con cách này. Như Ngọc Thiện đang hành, nhưng mà hành không có tới đâu hết. Ta nói rồi, không lên được Tam Bảo thì cứ ngồi tại nhà hành đúng chu kỳ.",

    "[35:52] Sư Phụ: Cái pháp này là lấy điển trên của các vị. Lấy cái thanh điển trên kết hợp với năng lượng để nuôi lục phủ ngũ tạng, đưa ra các tứ chi. Lấy tinh khí thần hòa nhập lại một để trở về cái tam hoa tụ đỉnh. Nó rất là thần thông. Cái xác Tịnh Bảo của ta hành, ta mới cho hành đó.",

    "[36:44] Sư Phụ: Nhưng hành cái đó thời gian đầu các con phải tiết chế dục một chút. Phải có kỷ luật với bản thân. Tại vì khí nó phát lực phải dẫn, cố gắng dùng ý niệm để dẫn đi. Hành pháp đó hỏa hầu nó sẽ đốt nóng sau xương sống của các con. Các con sẽ lúc nào cũng thấy tỏa nhiệt. Nhưng mà người các con đa số âm hàn khí thì lấy cái đó tỏa ra nó mới được, để dương khí lên. Các con biết tại sao các con bị âm hàn khí không? Dương các con không có đủ. Người mà đầy đủ dương, hàn không nhập được. Nên hành cái pháp đó để bổ sung cái dương khí cho mình.",

    "[38:02] Sư Phụ: Hành cái pháp này ba ngày đầu hành ngày hai lần. Qua ngày thứ ba hành một lần vào buổi chiều. Con hành xong buổi sáng con sẽ rất là khỏe. Thần khí của con rất là sáng. Kết hợp với dương khí buổi sáng cực kỳ tốt. Cơ thể các con cố gắng vận động để cho những cơ bắp của các con, thân thể của con nó giãn ra, nó mới hấp thu được. Cố gắng tập luyện để xương cốt của mình nó giãn ra, những đường kinh mạch khi đẩy điển nó đi xuống nó giãn ra, thanh thông.",

    "[39:10] Sư Phụ: Các con ăn chay nhiều khi các con thiếu chất. Phải bổ sung những cái chất để cơ thể nó đạt được. Thiếu chất mới ra nhiều bệnh. Hiểu không? Mà thôi, nghiệp nó tan. Tâm phải rộng lượng lên, thấy chưa, chuyển hóa đi. Tịnh Quân nó đã bị sư phụ quở cho rồi, còn con nữa. Phải mở cái tâm của mình ra, học cái hạnh Mẹ Quan Âm vào. Mẹ có bao giờ giống tâm của con đâu. Chỉ có con mới giống con thôi. Mình học cái hạnh của Mẹ, mình mang cái từ bi của Mẹ vào.",

    "[40:00] Sư Phụ: Thôi ta cũng có đôi lời, nhớ chủ yếu về nhắc nhở các con về cái lễ 20, 21 tháng 11. Cái lễ đó của Tôn Sư. Lễ này là lễ lớn nhất trong đạo tràng. Ta cũng mong các con làm sao cái lễ đó được trang nghiêm, sắp xếp được mọi thứ đâu vào đấy. Đặt cái tâm cung nghinh Tôn Sư, các Ngài. Biết đó là ngày của Tôn Sư nhưng chúng ta cũng phải tri ân lên chư Phật. Đều chung một đạo tràng lo cho chúng sanh.",

    "[40:56] Sư Phụ: Và cũng mong các con những gì ta khai thị đó, tự chuyển hóa trong chính mình. Coi mình ra sao, như thế nào rồi tự nhắc nhở. Thuận duyên phải cố gắng tiến tu trọng đạo, tu vì chính mình hơn. Đừng quên nhắc bản thân mình, bận quá quên đi tu. Rõ chưa? Trau dồi cái hạnh của mình càng ngày càng lớn để chính nguyện lực của mình định hóa đi.",

    "[41:48] Sư Phụ: Rồi cố gắng quay về... cha mẹ của các con thời gian gọi là tính bằng ngày bằng tháng. Cố gắng từ bi, hiếu đạo, chăm ông bà. Tính ra ông bà cũng có cái phước, không có ông bà thì đâu có các con. Con phải hiểu điều đó. Nhờ ông bà mới sinh ra những người như con.",

    "[42:18] Sư Phụ: Còn con, cố gắng vững cái tâm mạnh mẽ lên, không vì chút như vậy. Tinh tấn tu tập hành trì. Tiết chế cái khẩu của mình lại. Tu rồi thì nói những cái gì nó từ ái. Phải khởi lòng từ hơn, không dính mắc những cái nhỏ. Cái gì xả ly được xả ly, học cái sự kham nhẫn trong đó. Rõ chưa? Mà Ngọc Thiện với Ngọc Tánh cố gắng nha. Tỷ muội huynh đệ chung hòa cuộc sống, nâng đỡ nhau.",

    "[43:06] Sư Phụ: Đôi khi các con những người tu đi Phật sự, mỗi người thế nào ta nói đảm bảo một hai ngày sau cũng có chuyện. Cái chuyện này là do những hương linh, chúng sanh nó gá lên. Ông bà Cửu Huyền một phần, còn những chúng sanh nó gá lên. Nên mình cảm thấy cái tâm của mình nó bất ổn thì thanh định cái tâm lại, thỉnh nguyện lên ngôi trên, thỉnh nguyện lên Hộ Pháp, rồi thỉnh nguyện lên ông bà Cửu Huyền trợ cho con: con đi Phật sự về con cảm thấy tâm con bứt rứt, khó chịu, sân si, con thỉnh các Ngài trợ duyên cho con đưa những hương linh này đi. Có những chúng sanh nhỏ họ bám víu vào thân thể chúng ta, nên mình phải giữ cái tịnh tâm của mình.",

    "[44:12] Sư Phụ: Khi đi đâu về một việc Phật sự các con cũng vậy. Nếu tốt, ở trước cửa các con có một cái nồi xông, các con bước vào xông cái khói rồi bắt đầu về thỉnh nguyện đảnh lễ Phật. Khi đi thưa, khi về trình: con trình con đã về tới, hôm nay con về tại đây con cũng thỉnh nguyện thần lực của các Ngài, thần lực chư vị Long Thiên Bát Bộ Hộ Pháp ở đây đưa những hương linh có duyên với con vào về đạo tràng, đưa cho họ tiến tu. Dùng cái sự khẩn nguyện để thanh tịnh trong thân thể của mình. Nhắc nhớ nha, nhắc phải làm, chứ không phải là để đó.",

    "[45:00] Sư Phụ: Phải ghi nhớ những chuyện này để chúng ta tu. Mình là người tu, đi về công việc rồi phải lễ Phật, lễ ông bà. Những cái nhỏ nhặt đó mà lại giúp mình hiểu được, nhắc nhở mình để mình tu. Ta đi đâu cũng vậy, ta phải thưa phải trình sư phụ, phải thưa trình các Ngài. Mình phải tập cái nề nếp như thế. Hôm nay ta về đây ta được phép ta cũng phải trình Tôn Sư cho con được phép về nói chuyện, nhắc nhở các huynh đệ. Mình phải như thế, mình giữ cái phép, giữ cái lễ. Cũng đồng thời điều đó để làm gì? Để mình giảm cái bản ngã của mình.",

    "[46:02] Sư Phụ: Thì thôi ta nhắc nhở những điều như vậy để các con cố gắng. Tu đâu có cái gì xa vời to lớn, hằng ngày nhỏ nhặt thôi. Còn ai muốn hơn, ai muốn cao, ai muốn xưng thì cho xưng. Mình thấp bé nhất xã hội. Rõ chưa?",

    "[46:32] Sư Phụ: Thôi cũng muộn rồi. Ta cũng đến giờ phải về. Thôi ta chào các con nha. Cố gắng nhận điển và trì bài Dược Sư nhiều vào. Ngọc Thiện có gì muốn trình ta nữa không? Ta thấy tâm con dạo này cũng có chuyển hóa. Cảm ơn Mẹ Linh Sơn Thánh Mẫu, cũng nhờ Sư Phụ không bỏ mặc. Thôi ta đi nhé.",

    "[47:28] Đệ tử nam: Dạ chúng con xin cung tiễn Ngài.",

    "[47:32] Đồng thanh trì Chú Chuẩn Đề (3 biến): Nam mô tát đa nẫm, tam miệu tam bồ đà, cu chi nẫm, đát điệt tha, án chiết lệ chủ lệ chuẩn đề ta bà ha. (3 lần)."
]

# ==============================================================================
# 2. NGUYÊN VĂN CHUẨN XÁC: THOẠI 261127_223511 (29:16)
# ==============================================================================
TITLE_2_RAW = "BẢN BÓC TÁCH NỘI DUNG GHI ÂM KHAI THỊ THƯỢNG HOÀNG VỀ ĐẠO TRÀNG"
SUB_2_RAW = "(Nguồn: Thoại 261127_223511.m4a — Thời lượng: 29:16 — Bóc tách chi tiết từng phân đoạn)"

RAW_2 = [
    "[01:41] Thượng Hoàng: Hôm trước các con về lãnh lễ Mẫu. Hôm nay ta lại về đây. Không nhận ra ta à?",

    "[02:18] Đồng thanh niệm hồng danh: Nam mô Ngọc Hoàng Thượng Đế Vô Cực Đại Thiên Tôn. Nam mô Ngọc Hoàng Thượng Đế Vô Cực Đại Thiên Tôn. Nam mô Ngọc Hoàng Thượng Đế Vô Cực Đại Thiên Tôn.",

    "[03:08] Thượng Hoàng: Có một cái ly trà [không rõ tiếng]. Nay ta về xem đạo tràng ra sao. Coi các con còn nhớ ta không?",

    "[03:37] Đệ tử nữ: Dạ nhớ.",

    "[03:38] Đệ tử nam: Ngày nào cũng trì.",

    "[04:15] Thượng Hoàng: Chuyện của đạo sắp chuyển hóa rồi đó. Hôm nay ta về đây... tuy còn buồn một chút về gia đình, nhưng mà...",

    "[05:13] Thượng Hoàng: Các con quên một điều. Các con phải vận dụng cái khí thiên địa. Cái này ta nói xíu trong bài pháp của ta. Các con đã có những cái pháp hành để đi vào tâm tánh của mình. Các con quên mất hòa nhập thiên địa. Khi các con hòa nhập thiên địa... Cái này ta đang lấy pháp của thiên địa. Trì danh hiệu của ta, trì danh hiệu của một vị, nhập vào một vị.",

    "[06:16] Thượng Hoàng: Không phải. Thiên địa. Hòa nhập vào trong thiên địa là tan rã ra thiên địa. Muốn nghĩ thiên có thiên, muốn nghĩ địa có địa. Trong thiên địa hòa nhập vạn vật, chúng sanh. Các tinh không có thiên địa. Nghĩ ở đâu ở đó có mặt.",

    "[06:51] Thượng Hoàng: Thì cái chỗ này nè, các con trì một câu chú niệm Phật... Ta nói chẳng hạn như đạo tràng đang trì Chuẩn Đề. Câu chú Chuẩn Đề, nhập vô ngại ngay tức khắc. Các con quên, trì câu hồng danh Nam mô A Di Đà Phật, nhập vào thế giới Tịnh Độ, mượn thiên địa để nhập. Nhiều khi Tịnh Bảo đi làm việc thiện sự, định cái tâm nhập liền. Trì ngài Địa Tạng, Địa Tạng nhập Địa Tạng. Trì một vị nào đó, vị nhập vị đó.",

    "[07:59] Thượng Hoàng: Thì cái này các con phải cảm ngộ trong thiên địa. Cảm ngộ. Chứ cơm áo gạo tiền, cảm ngộ cơm áo gạo tiền nhiều quá, cảm ngộ công việc nhiều quá, nên vòng xoáy nghiệp nó kéo. Ta nói cái này các con hiểu không?",

    "[08:27] Đệ tử nữ: Dạ cha.",

    "[08:33] Thượng Hoàng: Thâm nhập chưa?",

    "[08:35] Đệ tử nam: Dạ.",

    "[08:40] Thượng Hoàng: Có những cái sự nhiễu loạn trong cái thế giới này, thiên địa này nó có những cái tầng năng lượng nó nhiễu loạn cái tâm trí của chúng sanh. Tất nhiên, có chánh thì có tà. Các con hòa nhập thì các con cũng gặp những cái tà niệm. Thì những lúc các con gặp tà niệm thì các con phải dùng chánh niệm: không phải của mình, tư tưởng này không phải của mình. Tỉnh ngay tức khắc. Cái này định lực của các con phải mạnh, các con phải hành trì. Định lực các con yếu tà đạo nó dẫn các con đi, nó dẫn dần. Nên ví dụ các con mà có thấy tà niệm vọng tưởng, chợt nhé luôn mình kéo: không phải của mình, nhập luôn vào một vị nào đó. Một vị mà mình mến mộ, vị Phật, vị Bổn Tôn nào... nhập vào. Đẩy cái năng lượng đó đi. Bắt đầu hội tụ lại năng lượng trong chính mình.",

    "[10:28] Thượng Hoàng: Nên các con trong thời nay... cứ nhập trong cảnh, nhập vô pháp. Còn một cái pháp nữa là nhập cả tam thiên đại thiên thế giới, như Tịnh Bảo có truyền đó, thành hành định. Pháp thực chất là gì? Đáng lẽ mấy cái pháp này của đạo sư các con dạy, nhưng hôm nay ta thấy vui ta nói một chút, ta cũng chỉ cho các con cái pháp nhập thiên địa. Nhưng cái pháp này phải mạnh, miên mật và đủ cái định con mới vô được.",

    "[11:45] Đệ tử nam: Thượng Hoàng ơi, cái pháp này là tức tâm thành Phật?",

    "[11:48] Thượng Hoàng: Chính xác. Con đã nghĩ một vị nào đó, con đã nhập cái hạnh, cái nguyện của con trong vị đó. Đó là pháp để tu. Còn hằng ngày các con có cái thân phàm này, sống cuộc đời phàm này, con phải nuôi dưỡng cái tâm Bồ Đề, nuôi dưỡng cái hạnh nguyện. Có nhiều người ta thấy thời nay nói tánh, kiến tánh thành Phật, không phải vậy. Cái người đã chứng vào không, hằng ngày họ sống thuận theo tự nhiên. Họ thấy đó rồi, nhưng mà họ nuôi dưỡng cái nguyện của họ. Chứ không phải họ tách rời ra rồi 'ta thấy tánh, ta đi bản ngã'.",

    "[12:48] Thượng Hoàng: Người thấy cái tánh là người như như bất diệt. Là sao? Là cái người này họ không có mang cầu vào trong thế gian. Họ sống an trụ trong cái tâm, trong cái thiện nguyện, Bồ Đề. Họ mặc định, họ không tham đắm, không tự đại. Họ sẽ an trụ trong cái tánh của họ và họ sửa chính bản thân. Họ thấy tánh là một chuyện nhưng cái tâm phàm của họ là một chuyện. Chứ không phải thấy tánh là tịnh hóa tâm phàm đâu. Thấy tánh đây là cái tâm đạo của họ đã thấy. Họ đã thấy được đường rốt ráo họ đi. Nhưng mà trở về cái thân này có phải còn tham sân si không? Thì cái người đó phải thấy được cái tánh và bắt đầu về 'à, đã thấy được', bắt đầu quay trở về va chạm tham sân si, để sửa nó rốt ráo được, để cái tánh nó không bị mờ đi.",

    "[14:04] Đệ tử nam: Dạ.",

    "[14:05] Thượng Hoàng: Nên ta chỉ cho các con thấy chỗ này, tự nhiên các con sẽ hiểu được người nào tu. Thời này tham thiền sơ định cũng bước vào tu, nên đừng có ngộ nhận. Con chỉ sửa tâm cho ta, sửa tâm. Các con vận hành những cái pháp dùng thiên địa đắc thành. Các con cứ vậy, mượn năng lượng của thiên địa, quy tụ vào. Cái người mà biết vận dụng thiên địa, người ta vận dụng cái linh khí của trời đất để nạp vào, để họ nuôi cơ thể, họ vận chuyển.",

    "[15:00] Thượng Hoàng: Nhưng mình phải tiết chế dục vọng. Không phải dục vọng là một cái xấu, nó là thiên địa đã sinh ra như vậy. Nhưng mình người tu luyện mình tiết chế dục vọng, không phải mình phóng. Chuyện vợ chồng là phải có. Đó là đạo. Đạo là không có tốt cũng không có xấu, mà nó phải thuận theo cái tự nhiên, đủ, phải dung hòa.",

    "[16:08] Thượng Hoàng: Đạo tràng bây giờ chỉ có Ngọc Thiện là ăn chay... Tịnh Bảo cứ hay ghẹo là tao chuyển tài sản qua... ăn nhàn. Cố gắng lo cho đạo tràng. Các con học đi, có cái gì đâu mà cho. Đâu phải cho cái gì to lớn. Con phải chia sẻ. Ta chỉ nhắc vậy thôi.",

    "[18:24] Thượng Hoàng: Sắp tới thời cuộc, sắp tới đoạn rồi. Các con an phận thì được, không nên làm gì lớn. An phận tu tập, và làm những điều tại đạo tràng, cố gắng nhẫn nại rồi cũng có thay đổi cho tụi con. Còn đạo tràng thì ta luôn luôn quan tâm đến. Lão sư của các con xuống cho các con sắp xếp lại mà, an tâm.",

    "[19:21] Thượng Hoàng: Còn có cái phần tà, tất nhiên nó mới khởi thì phải đấu. Các con làm lợi lạc cho chúng sanh thì các con phải chịu cái phần nghiệp đánh của chúng sanh. Nhưng ta nói là các con đừng nghĩ tới nó. Kệ nó. Nó có đâm mình, nó có làm mình... phải gánh cho chúng sanh. Khởi cái từ. Các con không nghĩ tới nó thì các con ít chiêu cảm. Cái tầng năng lượng trong cái vũ trụ này đi theo sự chiêu cảm. Chúng sanh giữ được những cái từ chiêu cảm của tâm chư Phật. Các con khởi những cái tham sân si là các con chiêu cảm tà khí. Nó đi như vậy. Các con đã hiểu được điều đó. Kệ nó, tăng cái lo đạo tràng hơn là chuyện đó chứ.",

    "[20:05] Thượng Hoàng: Thôi, ta cũng có đôi lời nhắc nhở, chia sẻ một chút. Các con tu tập hoàn thành đại đạo. Tịnh Bảo nhiều bí kíp lắm mà các con không biết.",

    "[20:27] Đệ tử nữ (cười): Trời ơi, để làm gì? Có chia sẻ cho biết gì đâu!",

    "[20:32] Thượng Hoàng (cười): Nói là duyên chưa đến.",

    "[20:38] Thượng Hoàng: Thôi vậy các con cố gắng trợ cho các hàng đệ tử. Ta thấy các con nên trợ cho Bảo Hương trong cái đợt này. Cha mẹ già gần trăm tuổi. Cố gắng trợ cái tâm cho nó, đừng để nó bị phân tâm. Riêng bước tới ngưỡng với âm ta cũng mừng cho nó, nhưng về nhà ba mẹ già... Các con phải có cái tâm hỗ trợ cho Bảo Hương nhiều một chút. Nói vậy chứ nó cũng là đệ tử đầu của đạo tràng. Những đứa sau Thiện Dung, Thiện Nữ đồ vậy chứ thực ra tâm đạo chưa bằng nó. Nó đã trải qua những sóng gió, nó đã nuôi được cái thiện nguyện, và nó đã kiên trì. Thân nữ, cha mẹ già nên cũng cố gắng động viên.",

    "[21:55] Thượng Hoàng: Hãy nhìn những cái tu của họ. Còn Thiện Dung, Thiện Nữ, và những đệ tử khác, thực ra cũng có cái tâm, nhưng mà đó là tâm sơ khởi. Tâm sơ khởi ta cũng tán thán chứ không phải không tán thán. Nhưng mà người bước đi trong đạo mà trải qua nhiều thăng trầm, ta vẫn giữ được tâm cầu đạo, cái đó mới là cái quý. Còn Thiện Dung cũng là một cái phương tiện để chuyển hóa nó từ từ, để nó hiểu rõ cái thiện này. Kể cả Thiện Nữ, Thiện Nữ được cái phước nó lớn, từ đó nó mạnh dạn đi làm những việc Phật sự. Tới gặp biến cố đi rồi sẽ hiểu, nhưng thực ra Thiện Nữ cũng là người có chánh kiến.",

    "[23:12] Thượng Hoàng: Sau này đối trước các hàng đệ tử, những việc Phật sự, các con phải tôn ti trật tự trước cho các hàng đệ tử. Không phải thấy Thiện Nữ, Thiện Dung hoặc những đệ tử khác họ có sự năng nổ, sốt sắng trong đạo tràng mà mình bỏ qua thứ tự tỷ muội đàng hoàng. Cứ Hạnh Quang, Bảo Hương rồi xuống để tôn trọng, để những thế hệ trước họ thấy. Tại vì cái người đi sau, người làm sau họ hay mang cái tinh thần ở đời: họ nghĩ họ cống hiến nhiều họ sẽ được vị thế cao. Không phải. Cái cống hiến đó là cái phước của họ, còn những người âm thầm người ta làm nó còn lớn hơn.",

    "[24:10] Thượng Hoàng: Nên mình để cái đạo tràng của mình không có tình trạng đó. Sư tỷ là sư tỷ. Các con muốn bất kỳ một việc gì lớn của đạo tràng, con phải hỏi sư tỷ trước. Để cho nó không có cái gọi là: à, đạo tràng này thấy những người có tiền, những người làm được việc rồi trọng hơn. Không. Các con phải giữ được cái dung hòa đó, cái bình đẳng đó, nhưng mà thứ tự tôn ti trật tự phải rõ ràng. Ta nhắc cái chỗ này để các con xử lý cho khéo.",

    "[24:46] Thượng Hoàng: Thôi, có chút việc đó thôi. Cố gắng. Mè nheo đó, đừng có xin tiền. Mới một cục mà... Phận quá khó tu. Yên tâm đi, kể cả ta và các ngài rất là muốn cho các con, nhưng nó phải thuận với nhân quả, phước của người nhận được. Chứ bản thân ta cho, ta vác đi cho, nó phải đúng nguyên trình, không phải muốn là được. Nhưng mà biết phước của các con: các con lo phụng sự Tam Bảo, không có sợ đói đâu.",

    "[25:42] Đệ tử nữ (cười): Nhưng mà cha cứ bật chế độ ưu tiên...",

    "[25:46] Đệ tử nam (cười): Hỏa tốc!",

    "[25:55] Thượng Hoàng: Từ từ rồi nó sẽ đến. Con thả lỏng đi.",

    "[26:01] Đệ tử nữ (cười): Nằm chờ hoài. Năm bao nhiêu mà chờ!",

    "[26:09] Thượng Hoàng: Một cục của nó mới nhận bằng bao nhiêu lâu con đi làm?",

    "[26:14] Đệ tử nam & nữ: Mười năm.",

    "[26:20] Đệ tử nữ (cười): Cha thấy không? Ngọc Thiện phước báu nhiều, thực ra Ngọc Thiện đâu thiếu gì đâu.",

    "[26:28] Đệ tử nam (cười): Ngọc Thiện đang lo là nhận cái cục từ từ sẽ tới vào năm cuối cùng.",

    "[26:37] Thượng Hoàng: Biết khi cái người mà họ đã có phước đủ á, họ không cần những thứ vật chất. Các con ví dụ các con ăn, thấy cái gì hay, các con mua về tặng, chia sẻ, là cái tình. Chỉ có những người thiếu thốn mới cần cái đó. Thôi, khổ mới tu, chứ đầy đủ quá khó tu. Ta chỉ lo cái vấn đề của chúng sanh thôi, có tịnh tài ta cho chúng sanh thôi.",

    "[27:25] Thượng Hoàng: Ta thấy bữa giờ trong đầu của Tịnh Bảo nó nghĩ phương tiện đi lại. Thực ra nó cũng chỉ mong muốn có phương tiện đi cho thuận tiện, chứ thực ra nó cũng hài lòng với cuộc sống hiện tại rồi. Nhiều khi đi đâu để thêm xe, không phải hai xe, ba xe... Ta cũng hiểu. Thôi từ từ, cái đó để ông bà lo. Cái này là phước của ông bà. Mỗi các con thì cái phước là ông bà nhận xuống phân chia. Ta có ký sắc lệnh đưa xuống, dưới thần của ta xuống thì phải đưa xuống qua tổ tiên, từ tổ tiên mới đưa xuống cho tụi con, chứ không phải tự xuống đâu. Ta phải phong ban cho tổ tiên.",

    "[28:46] Thượng Hoàng: Thôi muộn rồi. Thôi ta chào các con nhé.",

    "[29:02] Đệ tử nam: Đệ tử chúng con xin cung tiễn Thượng Hoàng quy vị.",

    "[29:06] Đồng thanh trì Chú Chuẩn Đề (3 biến): Nam mô tát đa nẫm, tam miệu tam bồ đà, cu chi nẫm, đát điệt tha, án chiết lệ chủ lệ chuẩn đề ta bà ha. (3 lần)."
]

# ==============================================================================
# 3. BẢN LIỀN MẠCH 1 (Sát nguyên bản 214655 — mượt mà, bỏ trùng lặp & nhân xưng)
# ==============================================================================
TITLE_1_SEAMLESS = "BÀI PHÁP KHAI THỊ TU TẬP VÀ HÀNH TRÌ MẬT TÔNG (BẢN LIỀN MẠCH)"
SUB_1_SEAMLESS = "(Biên tập liền mạch, bám sát nguyên bản từ Thoại 261127_214655.m4a)"

SEAMLESS_1 = [
    "Mang hạnh nguyện độ cho chúng sanh, làm mà không chấp làm thì phước đức tự đầy đủ. Người tu ở chung một nhà cần cố gắng thương yêu nhau. Không dễ gì tìm được người cùng tu tập, cùng đi trên một con đường và đồng tâm khởi một pháp. Đừng khởi những tâm phàm của mình ở trong đó mà phải biết nâng đỡ nhau; khi một trong hai người khởi lên tập khí thì người kia cần nâng đỡ, không dính mắc vào nhau mà xả bỏ, học lấy hạnh xả ly.",

    "Ai trên con đường tu cũng sẽ trổ ra nghiệp phàm và tâm chấp cũ. Chưa kể những khi đi ra ngoài, có những hương linh chúng sanh gá vào, về làm phá thân, loạn tâm. Khi biết mình bất ổn thì phải định tĩnh lại cái tâm, tự xem xét mình hành xử như vậy đã đúng chưa, vì sao lại khởi tâm như vậy. Bất cứ chuyện gì cũng phải quay lại quán chiếu chính mình, vì sự xao động ấy sẽ phá từ bên trong các mối quan hệ. Hãy định tâm bình tĩnh lại, quán chiếu với tâm hoan hỷ thì sẽ vượt qua được.",

    "Đi càng dài, tu càng sâu thì càng nhiều thử thách, mà thử thách trước tiên nằm ngay trong huynh đệ với nhau để xem cách ứng xử ra sao. Tại sao lo cho chúng sanh bên ngoài được mà trong huynh đệ lại không lo được? Đôi khi mải lo cho chúng sanh nhiều quá mà quên đi việc nhà mình. Phải tu từ trong nhà, từ huynh đệ và đạo tràng trước, rồi mới từng bước đưa chân ra ngoài lo cho chúng sanh.",

    "Nhà ở sát đạo tràng, mỗi khi chúng sanh về đông cần chú ý kiểm tra cửa nẻo trước khi ngủ và biết dùng pháp đã học để trấn giữ nhà cửa. Mỗi lần ngồi tu hành pháp tại gia đạo, quán Cửu Tự hoặc chữ Vạn ấn trấn thẳng xuống ngôi nhà, trấn từ trên không trung xuống phủ trọn khu đất để giữ gìn bổn mạng của ngôi nhà. Có pháp mà không dụng ý, dụng tâm hành trì thì lâu ngày công hạnh bị mai một đi rất uổng phí.",

    "Được duyên về sát đạo tràng tu tập là nhờ thuận duyên của ông bà Cửu Huyền và cha mẹ hiện tiền trợ duyên. Hãy dùng tâm ý hằng ngày để quan tâm ông bà, cha mẹ, đừng để họ cô đơn. Ông bà, cha mẹ không cần điều gì lớn lao, không thiếu ăn hay thiếu vật chất, mà thiếu tình thương và sự quan tâm tinh tế từ những việc nhỏ nhặt trong cuộc sống hằng ngày. Làm gì trước tiên cũng phải nghĩ đến cha mẹ, bởi có được ngày hôm nay là nhờ phước của ông bà, cha mẹ.",

    "Dịp lễ vía Tôn Sư (ngày 20–21 tháng 11) và lễ vía Đức Từ Phụ (ngày 17 tháng 11) có thể kết hợp tổ chức trang nghiêm để thông tri cho các đệ tử về làm lễ quán đảnh và lễ tạ pháp sau một năm tu hành — tạ Tôn Sư, tạ các Ngài, tạ ơn trên và cha mẹ. Buổi lễ không cần quá lớn lao nhưng phải thật ý nghĩa, để các đệ tử nhìn thấy mà trân quý giáo pháp, bởi pháp rất trân quý, không phải muốn là có được. Làm việc gì cũng sẽ có chút chướng ngại, nên từ trước lễ cần giữ tâm thanh tịnh, sắp xếp trên thuận dưới hòa, luôn nghĩ tới việc lớn; dù có sân si hay bực dọc cũng phải định tâm lại.",

    "Phát tâm đi cúng thí tại các nghĩa trang là tâm tốt và mang lại lợi lạc cho chúng sanh, nhưng đi làm lợi lạc chúng sanh cũng phải gánh ba phần nghiệp của họ. Vì vậy cần soi xét kỹ người nào nên đi và người nào không nên đi; người nhạy âm quá thì nên ở nhà, mỗi tháng chỉ nên đi một lần theo sự sắp xếp chung.",

    "Khi đạo tràng đã được sắp xếp ổn định, thuận duyên, người tu cần đặc biệt nhắc nhở mình: đôi khi thuận quá lại khiến mình quên đi cái tâm tu. Thuận cảnh còn ghê gớm hơn nghịch cảnh. Trong nghịch cảnh, người ta còn biết phấn đấu, còn nhìn nhận để đạt thành tựu; còn khi thuận lợi kéo dài lại dễ không hay biết gì. Hằng ngày tu tập phải quán chiếu tham sân si của mình ra sao. Càng được tu trong an yên, bình lặng thì càng phải soi vào chính mình cho thấu rõ bản chất của vô thường, khổ và vô ngã.",

    "Khi đã thấu rồi, hãy tự xét xem mượn thân này thì thân, khẩu, ý đã điều phục chưa, hạnh nguyện đã trau dồi lớn chưa. Đừng để sự an yên, bình lặng làm quên mất sự cố gắng; phải luôn nhắc mình thế giới này là huyễn. Ngoài việc cầu siêu cho chúng sanh, mục đích chính vẫn là trau dồi đức hạnh để giải thoát trong trí tuệ. An yên bình lặng là để tham thiền, ngộ đạo — xem mình ngộ được gì, thấu được gì và sửa được gì, chứ không phải bị dính mắc trong cái thuận.",

    "Càng thuận, càng bình lặng thì tu vi phải càng tiến lên, chậm mà chắc. Tu vi tiến ở đây là sự sở ngộ, là chuyển hóa thân để điều phục tâm, để khi nghịch cảnh và tham sân si va chạm, mình lấy công phu tu học để đối diện bằng trí tuệ. Nghiệp lực dù có lớn bằng núi Tu Di cũng chẳng bằng nguyện lực; phải lấy nguyện lực của mình mà đập tan nghiệp lực. Giai đoạn thuận duyên này hãy cố gắng tham thiền ngộ đạo để tinh khí thần ngày càng sáng, hòa hợp với thiên địa, làm gương cho những linh căn, thiên hồn khác nhìn vào mà cùng tu. Không thể cứ tà tà mà đạt được; phải xem đây là nhân duyên để đột phá trong tu vi, sở ngộ và trí tuệ.",

    "Sống trong bình lặng mà không thận trọng quán chiếu thì dễ bị ma kéo. Người tu phải luôn giữ chánh niệm trong sự thức tỉnh của chính mình. Dù ơn trên và chư vị đã sắp xếp ổn định từ trong ra ngoài, không thể nghĩ rằng mọi việc đã có các Ngài lo hết. Thấy được sự gia trì và phước báu đó thì bản thân càng phải nỗ lực trọn vẹn một trăm phần trăm để đạo tràng và nơi mình hộ trì được thịnh vượng. Phải lấy phước của mình để chuyển hóa kiếp nạn sắp tới, chứ không thể đợi gặp nạn rồi mới chạy về ôm chân Phật xin cầu. Màn này là màn nghiệp lực của chúng sanh trổ ra, mỗi người phải tự chuyển hóa linh hồn mình, bước lên một tầng cao vượt bậc. Muốn hành pháp phải thưa trình đầy đủ; muốn dạy đệ tử đồ chúng thì bản thân phải giữ chuẩn mực và vững vàng hơn họ.",

    "Trong huynh đệ cần biết chia sẻ, trau dồi công phu tu tập, đừng để tâm chai lì. Học đạo không phải để hơn thua hay thể hiện, mà để sở ngộ, tiếp thu tinh hoa và hiểu rõ bản ngã cũng như sở học của mình. Mấy huynh đệ quy tụ một nhà cần làm gương, tạo ra sự bình lặng trong hỷ lạc để chúng sanh nhìn vào mà noi theo.",

    "Tại đạo tràng Tam Bảo, mỗi người nên tự giác dành thời gian về phụ lau dọn, chăm nom bàn thờ và đạo tràng để thể hiện tấm lòng. Đây là việc chung chứ không phải của riêng ai, đừng ỷ lại rằng đã có người lo. Càng tu cao, càng đi sâu thì càng phải làm những việc nhỏ nhặt để thấy mình nhỏ lại. Ai muốn cao, muốn làm ông này bà nọ cứ kệ họ; mình cứ nhận mình là người thấp nhất để làm những việc thấp nhất. Muốn nhiếp độ chúng sanh thì trước hết phải nhiếp phục được bản thân mình. Chăm chút từng việc nhỏ, quét dọn, rót nước để thấy được ý nghĩa của đạo tràng; các Ngài hay ông bà không cần vật chất, nhưng điều cần là tấm lòng luôn thực hành phía trước. Lễ lạy trăm Phật cũng không bằng chăm nom ông bà, bởi mười phương chư Phật cũng từ Cửu Huyền mà ra.",

    "Đối với nghiệp duyên vợ chồng của người khác, đó là bài thi của họ, không nên dính líu sâu mà chỉ khuyên trên tinh thần trung lập — không đứng bên này cũng không đứng bên kia, lấy đạo để dung hòa vợ chồng. Trong đạo tràng và cuộc sống cũng vậy, tránh thị phi, tránh lôi kéo chỉ trích, lấy đạo để hỷ xả. Áp dụng điều này vào cuộc sống sẽ không bị vướng vào thị phi người đời, giữ được chính mình và giữ được đạo đức — đó gọi là Trung Đạo.",

    "Người tu cũng phải biết yêu thương và chăm sóc thân thể của mình, vì không có thân này thì không thể hành pháp, nhận điển để chuyển hóa và tiến lên tu vi cao được. Trong thân có nhiều tế bào cùng nhiều oan gia trái chủ, chúng sanh nương gá; hãy dùng năng lượng thanh tịnh, ấn điển của Phật pháp cùng tâm từ lan tỏa khắp toàn thân để tịnh hóa cơ thể vật lý. Khi cơ thể bất ổn thì dùng phương tiện thế gian để bù đắp. Nuôi thân ở đây không phải để nuôi dục vọng, mà để thân ổn, tâm an.",

    "Người đi làm việc âm và độ siêu nhiều mà không nhận điển nuôi thân thì âm khí sẽ hành và rút cạn năng lượng — có khi tu mười bữa mà đi một bữa đã bị âm hết. Vì vậy, bên cạnh việc niệm Phật, cần kiên trì hành pháp đúng chu kỳ, ngay cả khi không lên được Tam Bảo thì cứ ngồi tại nhà mà hành. Pháp này lấy thanh điển bên trên kết hợp năng lượng nuôi lục phủ ngũ tạng, đưa ra tứ chi, hòa nhập tinh khí thần làm một trở về tam hoa tụ đỉnh. Thời gian đầu hành pháp phải biết tiết chế dục vọng và giữ kỷ luật với bản thân; khi khí phát lực phải dùng ý niệm dẫn đi. Hỏa hầu đốt nóng dọc sau xương sống tỏa nhiệt giúp trục xuất âm hàn khí và bổ sung dương khí, bởi người đủ dương khí thì hàn khí không nhập được.",

    "Ba ngày đầu hành pháp ngày hai lần, qua ngày thứ ba hành một lần vào buổi chiều; hành xong buổi sáng thân thể sẽ rất khỏe, thần khí rất sáng, kết hợp với dương khí buổi sáng cực kỳ tốt. Nên kết hợp vận động, tập luyện cho cơ bắp và xương cốt giãn ra thì các đường kinh mạch khi đẩy điển đi xuống mới giãn mở, thanh thông và hấp thu được. Người ăn chay đôi khi dễ thiếu chất, cần bổ sung đầy đủ dưỡng chất để tránh sinh bệnh tật. Đồng thời mở rộng tâm lượng, học theo hạnh từ bi không chấp trước của Mẹ Quan Âm.",

    "Trong giai đoạn thuận duyên, đừng bận rộn quá mà quên đi tu; hãy trau dồi hạnh nguyện ngày càng lớn, giữ tâm vững mạnh, tinh tấn hành trì, tiết chế khẩu nghiệp để nói lời từ ái, khởi lòng từ hơn, không dính mắc chuyện nhỏ nhặt, biết xả ly và kham nhẫn. Quỹ thời gian của cha mẹ tính bằng ngày bằng tháng, hãy cố gắng từ bi hiếu đạo, chăm lo cho ông bà, cha mẹ.",

    "Mỗi khi đi Phật sự về, một hai ngày sau nếu thấy tâm bứt rứt, khó chịu hay sân si, đó thường là do hương linh, chúng sanh nhỏ bám víu, gá theo. Lúc ấy cần thanh định tâm lại, thỉnh nguyện ơn trên, Hộ Pháp và Cửu Huyền trợ duyên đưa những hương linh đó đi. Trước cửa nhà nên có nồi xông để bước qua xông khói khi về, rồi đảnh lễ Phật, giữ phép đi thưa về trình, thỉnh nguyện thần lực chư vị và Long Thiên Bát Bộ đưa những hương linh hữu duyên về đạo tràng tiến tu. Đi về công việc rồi lễ Phật, lễ ông bà, giữ nề nếp thưa trình là những việc nhỏ nhặt nhưng giúp giữ phép, giữ lễ và làm giảm dần bản ngã. Đạo không ở đâu xa vời to lớn mà nằm ngay trong những điều nhỏ nhặt hằng ngày. Cố gắng nhận điển, trì niệm Dược Sư và khép lại bằng Chú Chuẩn Đề thanh tịnh."
]

# ==============================================================================
# 4. BẢN LIỀN MẠCH 2 (Sát nguyên bản 223511 — mượt mà, bỏ trùng lặp & nhân xưng)
# ==============================================================================
TITLE_2_SEAMLESS = "BÀI PHÁP KHAI THỊ MẬT PHÁP HÒA NHẬP THIÊN ĐỊA VÀ AN TRỤ TỰ TÁNH (BẢN LIỀN MẠCH)"
SUB_2_SEAMLESS = "(Biên tập liền mạch, bám sát nguyên bản từ Thoại 261127_223511.m4a)"

SEAMLESS_2 = [
    "Trên con đường tu học, dù đã có những pháp hành để đi vào tâm tánh của mình, người tu thường quên mất một điều quan trọng là vận dụng khí thiên địa và hòa nhập thiên địa. Hòa nhập vào trong thiên địa là để tâm thức tan rã ra cùng thiên địa: muốn nghĩ thiên có thiên, muốn nghĩ địa có địa; trong thiên địa hòa nhập vạn vật, chúng sanh, nghĩ ở đâu thì ở đó có mặt.",

    "Từ chỗ hòa nhập ấy, khi trì một câu chú hay niệm Phật — chẳng hạn khi trì câu chú Chuẩn Đề thì nhập vô ngại ngay tức khắc; khi trì hồng danh Nam mô A Di Đà Phật thì mượn thiên địa để nhập vào thế giới Tịnh Độ. Khi đi làm việc thiện sự cũng định tâm nhập liền như vậy: trì danh hiệu ngài Địa Tạng thì Địa Tạng nhập Địa Tạng, trì niệm một vị nào thì hòa nhập tương ưng với vị đó. Điều này cần phải cảm ngộ trong thiên địa, chứ không phải đem tâm đi cảm ngộ cơm áo gạo tiền hay công việc đời thường quá nhiều để rồi bị vòng xoáy nghiệp lôi kéo.",

    "Trong thế giới và thiên địa này luôn tồn tại những tầng năng lượng làm nhiễu loạn tâm trí chúng sanh. Có chánh tất có tà, nên khi hòa nhập cũng sẽ gặp những tà niệm xen vào. Những lúc gặp tà niệm phải lập tức dùng chánh niệm nhận rõ 'tư tưởng này không phải của mình' và tỉnh thức ngay tức khắc. Muốn hành được điều này thì định lực phải mạnh và phải kiên trì hành trì; nếu định lực yếu, tà đạo sẽ dần dẫn dắt mình đi lạc. Ngay khi thấy tà niệm vọng tưởng chợt lóe lên, phải lập tức kéo tâm lại, nhập thẳng vào một vị Phật hay vị Bổn Tôn mà mình kính mộ để đẩy luồng năng lượng nhiễu loạn đó đi và hội tụ lại năng lượng trong chính mình.",

    "Ngoài pháp nhập thiên địa, còn có pháp nhập cả tam thiên đại thiên thế giới. Những pháp hành này đòi hỏi sự miên mật, tâm lực mạnh mẽ và đầy đủ định lực mới có thể bước vào. Đó chính là pháp tức tâm thành Phật: khi nghĩ tưởng một vị giác ngộ, mình nhập trọn hạnh nguyện của mình vào vị ấy. Đó là pháp để tu.",

    "Còn trong đời sống hằng ngày khi mang thân phàm, sống cuộc đời phàm, người tu phải không ngừng nuôi dưỡng tâm Bồ Đề và hạnh nguyện. Thời nay có nhiều người hay nói về tánh, về kiến tánh thành Phật nhưng lại không hiểu đúng. Người thực sự chứng vào không thì hằng ngày sống thuận theo tự nhiên và luôn nuôi dưỡng hạnh nguyện, chứ không phải tự tách rời rồi tự đắc chạy theo bản ngã.",

    "Người thấy tánh là người như như bất diệt — không còn mang tâm cầu cạnh vào thế gian, không tham đắm, không tự đại, mà an trụ trong tâm thiện nguyện, tâm Bồ Đề và quay về sửa chính bản thân mình. Thấy tánh là một chuyện, nhưng tâm phàm lại là chuyện khác; không phải thấy tánh rồi là tâm phàm tự động tịnh hóa. Thấy tánh mới chỉ là tâm đạo đã nhìn ra con đường rốt ráo để đi, còn khi trở về với thân này vẫn còn tham sân si. Bởi vậy, sau khi thấy được tánh, người tu phải quay trở lại va chạm với tham sân si để sửa đổi cho rốt ráo, giữ cho tánh giác không bị mờ đi.",

    "Thời nay nhiều người mới chạm vào sơ định đã vội ngộ nhận. Đừng ngộ nhận mà hãy chú tâm sửa tâm mình. Biết vận hành pháp thiên địa thì mượn linh khí trời đất nạp vào để nuôi cơ thể và vận chuyển khí lực. Song song đó, người tu luyện phải biết tiết chế dục vọng. Dục vọng không phải là điều xấu vì đó là điều thiên địa sinh ra; chuyện vợ chồng là đạo, mà đạo thì không có tốt cũng không có xấu, chỉ cần thuận theo tự nhiên, biết đủ, tiết chế và dung hòa chứ không phóng túng.",

    "Trong thời cuộc sắp tới còn nhiều biến động, người tu nên an phận tu tập, không nên chạy theo làm những việc quá lớn lao ngoài đời, mà chuyên tâm lo việc đạo tràng và giữ lòng nhẫn nại. Khi làm việc lợi lạc cho chúng sanh, tất yếu sẽ phải chịu phần nghiệp đánh và sự chống phá của phần tà. Đừng để tâm nghĩ tới nó, cứ mặc kệ nó mà khởi tâm từ bi. Các tầng năng lượng trong vũ trụ vận hành theo sự chiêu cảm: giữ được tâm từ thì chiêu cảm sự hộ trì của chư Phật, còn khởi tham sân si thì tự chiêu cảm tà khí. Hiểu được quy luật đó rồi thì cứ an tâm mà lo việc tu tập và đạo tràng.",

    "Trong đạo tràng cần biết hỗ trợ, động viên lẫn nhau, nhất là nâng đỡ những người có hoàn cảnh gia đình khó khăn, cha mẹ già yếu để họ không bị phân tâm trên đường tu. Những người mới bước vào đạo có tâm sơ khởi rất đáng tán thán và cần dùng phương tiện để chuyển hóa dần dần cho họ hiểu rõ đạo lý; nhưng điều đáng quý nhất vẫn là những người đã đi qua nhiều sóng gió, thăng trầm mà vẫn kiên trì giữ vững tâm cầu đạo và thiện nguyện.",

    "Đối trước các hàng đệ tử khi làm Phật sự, phải giữ vững tôn ti trật tự và thứ tự tỷ muội đàng hoàng để tôn trọng những thế hệ đi trước. Đừng thấy những người đi sau năng nổ, sốt sắng, có tiền bạc hay làm được nhiều việc mà bỏ qua thứ bậc. Người đi sau thường mang tinh thần ngoài đời, nghĩ rằng cống hiến nhiều thì sẽ được vị thế cao; thực ra sự cống hiến đó là phước của riêng họ, còn công đức của những người âm thầm phụng sự phía sau còn lớn hơn nhiều. Trong đạo tràng không được để xảy ra tình trạng trọng người có tiền hay phân bì vị thế; làm việc lớn phải biết thưa hỏi bậc đi trước, giữ được sự dung hòa và bình đẳng nhưng thứ tự tôn ti phải rõ ràng.",

    "Trong đời tu, khổ mới dễ tu, chứ đầy đủ quá lại rất khó tu. Mọi phước lộc, vật chất đều phải thuận theo nhân quả, phước nghiệp của mỗi người và đi đúng quy trình qua phước đức tổ tiên chứ không thể cưỡng cầu. Khi người ta đã có đủ phước thì không còn chạy theo vật chất, chỉ giữ cái tình chia sẻ và lấy tịnh tài lo cho chúng sanh. Cứ hết lòng phụng sự Tam Bảo, thả lỏng tâm thì không bao giờ sợ thiếu thốn, mọi sự rồi sẽ tự nhiên đến vào đúng thời điểm.",

    "Khép lại buổi khai thị bằng ba biến Chú Chuẩn Đề thanh tịnh: Nam mô tát đa nẫm, tam miệu tam bồ đà, cu chi nẫm, đát điệt tha, án chiết lệ chủ lệ chuẩn đề ta bà ha."
]

def main():
    base_27 = "TROLYTHIEN/13_CHUYEN_GHI_AM/Ket_qua/27.11"
    base_root = "TROLYTHIEN/13_CHUYEN_GHI_AM/Ket_qua"

    # 1. Raw 214655
    create_formatted_docx(TITLE_1_RAW, SUB_1_RAW, RAW_1, os.path.join(base_27, "Thoai_261127_214655.docx"), is_structured=False)
    save_text_file("\n\n".join(RAW_1), os.path.join(base_27, "Thoai_261127_214655.txt"))
    create_formatted_docx(TITLE_1_RAW, SUB_1_RAW, RAW_1, os.path.join(base_root, "Thoại 261127_214655.docx"), is_structured=False)
    save_text_file("\n\n".join(RAW_1), os.path.join(base_root, "Thoại 261127_214655.txt"))

    # 2. Raw 223511
    create_formatted_docx(TITLE_2_RAW, SUB_2_RAW, RAW_2, os.path.join(base_27, "Thoai_261127_223511.docx"), is_structured=False)
    save_text_file("\n\n".join(RAW_2), os.path.join(base_27, "Thoai_261127_223511.txt"))
    create_formatted_docx(TITLE_2_RAW, SUB_2_RAW, RAW_2, os.path.join(base_root, "Thoại 261127_223511.docx"), is_structured=False)
    save_text_file("\n\n".join(RAW_2), os.path.join(base_root, "Thoại 261127_223511.txt"))

    # 3. Seamless 214655
    create_formatted_docx(TITLE_1_SEAMLESS, SUB_1_SEAMLESS, SEAMLESS_1, os.path.join(base_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.docx"), is_structured=False)
    save_text_file("\n\n".join(SEAMLESS_1), os.path.join(base_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.txt"))
    create_formatted_docx(TITLE_1_SEAMLESS, SUB_1_SEAMLESS, SEAMLESS_1, os.path.join(base_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.docx"), is_structured=False)
    save_text_file("\n\n".join(SEAMLESS_1), os.path.join(base_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.txt"))

    # 4. Seamless 223511
    create_formatted_docx(TITLE_2_SEAMLESS, SUB_2_SEAMLESS, SEAMLESS_2, os.path.join(base_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.docx"), is_structured=False)
    save_text_file("\n\n".join(SEAMLESS_2), os.path.join(base_27, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.txt"))
    create_formatted_docx(TITLE_2_SEAMLESS, SUB_2_SEAMLESS, SEAMLESS_2, os.path.join(base_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.docx"), is_structured=False)
    save_text_file("\n\n".join(SEAMLESS_2), os.path.join(base_root, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.txt"))

    print("ALL 4 SETS REBUILT ACCURATELY!")

if __name__ == "__main__":
    main()
