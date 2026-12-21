# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from process_audio_transcripts import create_formatted_docx, save_text_file

# ==============================================================================
# BẢN LIỀN MẠCH 1 (Bám sát nguyên bản Thoại 261127_214655 — mượt mà, bỏ trùng lặp & nhân xưng)
# ==============================================================================
TITLE_1 = "BÀI PHÁP KHAI THỊ TU TẬP VÀ HÀNH TRÌ MẬT TÔNG (BẢN LIỀN MẠCH)"
SUB_1 = "(Biên tập liền mạch từ bản ghi âm Thoại 261127_214655.m4a — Ngày 27/11/2026)"

PARA_1 = [
    "Mang hạnh nguyện vào đời tu tập, dù có làm hay không làm thì phước đức vẫn tròn đầy. Người tu ở chung một nhà cần cố gắng thương yêu nhau. Không dễ gì tìm được người cùng tu, cùng đi trên một con đường và đồng tâm hiệp lực vì Phật pháp. Đừng khởi những tâm phàm phu, hẹp hòi mà phải biết nương đỡ nhau. Khi một trong hai người khởi lên tập khí, người kia cần biết hạ mình, nâng đỡ, không dính mắc vào đó mà xả bỏ, học lấy hạnh xả ly.",

    "Ai trên con đường tu cũng sẽ có lúc trổ ra nghiệp phàm và tâm tính cũ. Chưa kể những khi đi ra ngoài, có những hương linh, chúng sanh gá vào làm loạn pháp, loạn tâm. Bởi vậy, khi thấy bản thân bất ổn thì phải lập tức tĩnh tâm lại, tự xem xét mình hành xử như vậy đã đúng chưa, vì sao lại khởi tâm như vậy. Bất cứ chuyện gì cũng phải quay lại quán chiếu chính mình, vì sự xao động ấy sẽ phá hoại từ bên trong các mối quan hệ. Hãy giữ tâm bình tĩnh, quán chiếu với tâm hoan hỷ, tự tại thì mới có thể vượt qua được.",

    "Đi càng dài, tu càng sâu thì thử thách càng lớn, mà thử thách trước tiên nằm ngay trong huynh đệ với nhau để xem cách ứng xử ra sao. Tại sao lo cho chúng sanh ngoài kia được mà trong huynh đệ lại không lo được? Đôi khi mải nghĩ lo cho chúng sanh quá nhiều mà quên đi việc trong nhà mình. Người tu phải tu từ trong nhà, từ huynh đệ và trong đạo tràng trước, rồi mới từng bước đưa chân ra ngoài làm Phật sự.",

    "Tại nơi ở riêng, mỗi tuần cần xông nước tẩy uế hai lần, nhất là những khi chúng sanh về đông. Trước khi đi ngủ phải kiểm tra nhà cửa cẩn thận. Người học Mật pháp phải biết dùng pháp đã học để trấn giữ nhà cửa, mỗi khi ngồi tu hành pháp thì quán cổ tự dập thẳng xuống ngôi nhà, trấn bốn góc và phủ trọn khu đất từ trên không trung đánh xuống để giữ gìn bổn mạng của ngôi nhà. Đừng có pháp mà không dùng, đừng tu tập mà thiếu dụng tâm khiến diệu dụng bị mai một rất uổng phí.",

    "Được nhân duyên sống và tu tập tại đạo tràng là nhờ thuận duyên của ông bà Cửu Huyền và cha mẹ hiện tiền trợ duyên. Không cần phải làm điều gì quá lớn lao, điều quan trọng là biết hạ tâm ý xuống để quan tâm ông bà, cha mẹ từ những chuyện nhỏ nhặt, tinh tế trong đời sống hằng ngày. Làm việc gì trước tiên cũng phải nghĩ đến cha mẹ. Cha mẹ không thiếu ăn, không thiếu vật chất, mà thiếu tình thương và sự quan tâm. Có được ngày hôm nay là nhờ phước của ông bà, cha mẹ, nên người tu phải biết tinh ý và soi xét lại chính mình.",

    "Sắp tới dịp lễ vía Tôn Sư và lễ vía Đức Từ Phụ A Di Đà, có thể kết hợp tổ chức trang nghiêm, chuẩn bị hoa quả đầy đủ và thông tri cho các đệ tử về dự đông đủ để làm lễ tạ pháp sau một năm hành trì — tạ Tôn Sư, tạ chư vị, tạ bề trên và cha mẹ. Buổi lễ không cần quá lớn lao nhưng phải thật ý nghĩa, để hàng đệ tử nhìn vào mà biết trân quý giáo pháp, bởi pháp rất tôn quý, không phải muốn là có được. Làm việc gì cũng sẽ có chút chướng ngại, nên từ trước lễ cần giữ tâm thanh tịnh, nghĩ đến việc lớn, sắp xếp sao cho trên thuận dưới hòa; dù có bực dọc hay sân si khởi lên cũng phải định tâm lại.",

    "Việc phát tâm đi cúng thí, khai thị tại các nghĩa trang là tâm tốt và mang lại lợi lạc cho chúng sanh, nhưng đi làm lợi lạc chúng sanh cũng đồng nghĩa với việc phải gánh một phần nghiệp của họ. Vì vậy phải soi xét kỹ người nào nên đi và người nào không nên đi; người nhạy âm quá thì không nên đi, mỗi tháng chỉ nên đi một lần thật cẩn trọng theo sự sắp xếp chung.",

    "Khi đạo tràng đã được sắp xếp ổn thỏa, thuận duyên, người tu cần đặc biệt cảnh giác: đôi khi thuận lợi quá lại khiến mình quên mất tâm tu. Thuận cảnh còn ghê gớm hơn cả nghịch cảnh. Trong nghịch cảnh, người ta còn biết phấn đấu, nhìn nhận lại bản thân để vươn lên; còn khi thuận lợi kéo dài, dễ sinh buông lung mà không hay biết. Hằng ngày tu tập phải quán chiếu tham sân si của mình ra sao. Càng được sống trong an yên, bình lặng thì càng phải soi sâu vào chính mình để thấu rõ bản chất của vô thường, khổ và vô ngã.",

    "Khi đã thấu rõ, phải tự xét xem mượn thân này thì thân, khẩu, ý đã điều phục được bao nhiêu, hạnh nguyện đã trau dồi đến đâu. Đừng để sự bình lặng làm quên mất sự cố gắng, hãy luôn nhắc mình thế giới này là huyễn. Ngoài việc cầu siêu cho chúng sanh, mục đích chính vẫn là trau dồi đức hạnh để giải thoát trong trí tuệ; mượn sự bình lặng để tham thiền, ngộ đạo, thấy rõ mình ngộ được gì, thấu được gì và cần sửa những gì.",

    "Càng thuận duyên, càng bình lặng thì tu vi phải càng tiến chứ không được giậm chân tại chỗ. Tu vi tiến ở đây là sự sở ngộ, là chuyển hóa thân để điều phục tâm, để khi nghịch cảnh và tham sân si va chạm, mình có đủ công phu tu học để đối diện. Nghiệp lực dù có lớn bằng núi Tu-di cũng chẳng bằng nguyện lực; phải lấy nguyện lực của mình mà đập tan nghiệp lực. Hãy tận dụng giai đoạn thuận duyên này để tham thiền, ngộ đạo cho tinh khí thần ngày càng sáng, hòa hợp lại làm gương cho những linh căn, linh hồn khác nhìn vào mà cùng tu. Không thể cứ tà tà mà đi tới được; phải xem đây là nhân duyên để đột phá trong tu vi và sở ngộ.",

    "Sống trong bình lặng mà không tự quán chiếu, không giữ chánh niệm trong sự thức tỉnh thì dễ bị ma kéo theo. Dù bề trên và chư vị đã sắp xếp ổn định từ trong ra ngoài, không vì thế mà ỷ lại cho rằng mọi việc đã có các ngài lo. Thấy được sự gia trì và phước báu đó thì bản thân càng phải nỗ lực trọn vẹn để đạo tràng và nơi mình hộ trì được hưng thịnh. Phải tự tích lũy phước đức để chuyển hóa kiếp nạn sắp tới, chứ không thể đợi đến khi gặp nạn mới chạy về ôm chân Phật xin cứu. Thời kỳ này là lúc nghiệp lực chúng sanh trổ ra, mỗi người phải tự chuyển hóa linh hồn mình, bước lên một tầng cao vượt bậc. Muốn hành pháp và dẫn dắt đồ chúng thì bản thân phải có lòng thương và phải tu vững hơn họ.",

    "Trong huynh đệ vẫn còn tâm phân biệt thì cần chuyển hóa cho trọn, biết chia sẻ và trau dồi công phu tu tập, đừng để tâm chai lì. Người học đạo là phải học mãi; học không phải để hơn thua hay thể hiện, mà để sở ngộ, tiếp thu tinh hoa và nhận rõ bản ngã cũng như sở học của mình. Quy tụ dưới một mái nhà đạo tràng thì phải làm gương, cùng nhau tạo nên một không gian bình lặng và hỷ lạc để chúng sanh nương nhờ.",

    "Tại đạo tràng Tam Bảo, mỗi người nên tự giác dành thời gian phụ lau dọn, chăm nom bàn thờ Tam Bảo và các ban thờ để thể hiện tấm lòng. Đây là việc chung của đạo tràng, không phải việc riêng của ai, không nên ỷ lại rằng đã có người khác lo. Tinh thần hòa hợp, tương trợ ấy chính là đạo hạnh. Càng tu cao, càng đi sâu thì càng phải làm những việc nhỏ nhặt để thấy mình nhỏ lại. Ai muốn làm cao, muốn xưng danh này nọ thì mặc họ; mình cứ nhận làm người thấp nhất, làm những việc thấp bé nhất. Muốn nhiếp độ chúng sanh thì trước hết phải nhiếp phục được chính mình. Chăm chút từng việc nhỏ, quét dọn sạch sẽ để cảm nhận ý vị của đạo pháp; chư Phật hay ông bà không cần những thứ vật chất đó, mà quý ở tấm lòng sáng tỏ phía sau. Lễ lạy trăm Phật cũng không bằng chăm nom ông bà, cha mẹ, bởi mười phương chư Phật cũng từ cội nguồn hiếu đạo mà ra.",

    "Đối với nghiệp duyên vợ chồng của người khác, đó là bài thi riêng của họ, không nên can thiệp sâu. Chỉ nên khuyên nhủ trên tinh thần trung lập, không đứng về bên này cũng không bênh bên kia, mà lấy đạo lý để dung hòa vợ chồng. Trong đạo tràng cũng vậy, tuyệt đối tránh thị phi, tránh lôi kéo hay nói qua nói lại về người khác. Áp dụng tinh thần Trung Đạo này vào đời sống sẽ không bị dính mắc vào phiền não, giữ trọn được chính mình và giữ được đức hạnh.",

    "Người tu cũng cần biết yêu thương và quan tâm chăm sóc thân thể của mình, bởi không có thân này thì không thể hành pháp, nhận điển để chuyển hóa và tiến lên tu vi cao được. Trong cơ thể có vô số tế bào cùng những oan gia trái chủ, chúng sanh nương gá; hãy dùng năng lượng lành, thần điển và tâm từ để lan tỏa khắp thân thể. Khi cơ thể vật lý bất ổn thì cần dùng phương tiện thế gian để bồi bổ, chăm sóc. Nuôi thân ở đây không phải để nuôi dục vọng, mà để thân ổn tâm an, làm phương tiện chuyển hóa tâm thức.",

    "Về pháp hành chuyển hóa thân tâm, người đi làm việc âm và cầu siêu nhiều mà không nhận thanh điển để nuôi thân thì âm khí sẽ xâm nhập, rút cạn năng lượng — có khi tu mười bữa mà đi làm việc âm một bữa đã bị nhiễm âm khí. Bởi vậy, bên cạnh việc niệm Phật, cần kiên trì hành pháp đúng chu kỳ: lấy thanh điển bên trên kết hợp năng lượng nuôi dưỡng lục phủ ngũ tạng, dẫn ra tứ chi, đưa tinh khí thần hòa nhập làm một trở về tam hoa tụ đỉnh. Thời gian đầu hành pháp phải biết tiết chế dục vọng và giữ kỷ luật với bản thân; khi khí phát lên cần dùng ý niệm dẫn đi cho lan tỏa. Hỏa hầu sẽ đốt nóng dọc sống lưng, tỏa nhiệt giúp trục xuất âm hàn khí và bổ sung dương khí, bởi người đủ dương khí thì hàn khí không thể xâm nhập.",

    "Ba ngày đầu hành pháp có thể thực hành hai lần mỗi ngày, từ ngày thứ tư trở đi hành một lần vào buổi chiều tối; tránh hành buổi sáng khi thần khí chưa sâu để không bị mệt. Buổi sáng nên kết hợp đón dương khí và vận động, tập thể dục cho cơ bắp, xương cốt giãn ra thì đường kinh mạch mới thông suốt để hấp thu năng lượng. Người ăn chay đôi khi dễ thiếu chất, cần chú ý bổ sung đầy đủ vi chất dinh dưỡng để cơ thể khỏe mạnh, tránh sinh bệnh tật. Đồng thời mở rộng tâm lượng, học theo hạnh từ bi không chấp trước của Mẹ Quán Âm.",

    "Người tu phải giữ tâm vững mạnh, không vì chút chuyện nhỏ mà thối chí; tinh tấn hành trì, tiết chế khẩu nghiệp, nói lời từ ái, khởi lòng từ nhiều hơn, không dính mắc những chuyện vụn vặt, cái gì xả được thì xả ly và rèn luyện hạnh kham nhẫn.",

    "Mỗi khi đi làm Phật sự về, nếu thấy tâm bứt rứt, khó chịu hay dễ sân si, đó thường là do hương linh, chúng sanh còn bám theo. Lúc ấy cần thanh tịnh tâm lại, thành tâm thỉnh nguyện ơn trên, chư vị Hộ Pháp và Cửu Huyền trợ duyên tiếp dẫn những hương linh đó đi. Tốt nhất trước cửa nhà nên có nồi xông để bước qua tẩy trược khi về, rồi đi thưa về trình, thỉnh nguyện thần lực chư vị và Long Thiên Bát Bộ đưa những hương linh hữu duyên về đạo tràng quy y tu tập. Những việc tưởng chừng nhỏ nhặt như đi thưa về trình, lễ Phật, lễ ông bà lại chính là phép tắc giúp nhắc nhở mình tu tập và làm giảm dần bản ngã. Đạo không nằm ở điều gì quá xa xôi to lớn, mà nằm ngay trong việc hàng ngày chăm chút, dọn dẹp từng điều nhỏ bé trong thân tâm và đời sống.",

    "Kết thúc buổi khai thị bằng sự trì niệm thần chú Chuẩn Đề thanh tịnh: Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha."
]

# ==============================================================================
# BẢN LIỀN MẠCH 2 (Bám sát nguyên bản Thoại 261127_223511 — mượt mà, bỏ trùng lặp & nhân xưng)
# ==============================================================================
TITLE_2 = "BÀI PHÁP KHAI THỊ MẬT PHÁP HÒA NHẬP THIÊN ĐỊA VÀ AN TRỤ TỰ TÁNH (BẢN LIỀN MẠCH)"
SUB_2 = "(Biên tập liền mạch từ bản ghi âm Thoại 261127_223511.m4a — Ngày 27/11/2026)"

PARA_2 = [
    "Lắng nghe chiều buông để buông lắng lại hết mọi sự việc, nhẹ nhàng bước tiếp dòng đời phía trước và buông bớt chút duyên trần. Trên con đường hành trì, người tu thường quên mất một điều quan trọng là vận dụng khí thiên. Khi đã có pháp hành để đi sâu vào tâm thức, cần biết hòa nhập với thiên địa theo pháp của thiền đạo.",

    "Khi trì danh hiệu hay trì chú, tâm thức hòa nhập và tan rã vào thiên địa: muôn vị thiên có thiên, muôn vị địa có địa, trong thiên địa hòa nhập vạn vật, linh hồn thể ở đâu thì ở đó đều tương ưng. Chẳng hạn khi trì câu chú Chuẩn Đề, quán chiếu sâu vào câu chú để nhập vào Vô Ngại Ngã Định; khi trì câu hồng danh Phật, mượn năng lượng thiên địa để nhập vào thế giới Tịnh Độ. Những khi đi làm Phật sự, cũng cần giữ tâm nhập vào pháp như thế: trì danh hiệu Địa Tạng thì nhập vào hạnh nguyện Địa Tạng, trì niệm một vị nào thì tương ưng hòa nhập với vị đó. Điều này cần phải cảm ngộ trong thiền định, chứ không phải đem tâm đi cảm ngộ cơm áo gạo tiền hay công việc đời thường để rồi bị cuốn vào vòng xoáy nghiệp.",

    "Trong thế giới và thiên địa này luôn có những tầng năng lượng nhiễu loạn, dễ làm xáo trộn tâm trì niệm của người tu. Có chánh tất có tà; khi hòa nhập rất dễ gặp phải tà niệm, vọng tưởng xen vào. Những lúc gặp tà niệm, phải lập tức dùng chánh niệm cắt đứt ngay: nhận biết rõ đây không phải tư tưởng chân chánh và tỉnh thức tức khắc. Muốn hành được điều này thì định lực phải đủ mạnh, bởi nếu định lực yếu, cứ tà tà thì tà niệm sẽ dẫn dắt mình đi lạc. Ngay khi thấy vọng tưởng chớp nhoáng khởi lên, phải lập tức kéo tâm về, quy hướng nhập vào một vị thanh tịnh tối thắng để đẩy luồng năng lượng nhiễu loạn đó ra ngoài và hội tụ lại năng lượng trong chính mình.",

    "Ngoài ra còn có pháp nhập cả tam thiên đại thiên thế giới, lấy thiện ý và tâm tu làm pháp hành. Pháp hành đòi hỏi sự miên mật và đầy đủ định lực thì mới có thể sở ngộ. Pháp ấy gọi là tức tâm thành Phật: khi chuyên tâm nghĩ tưởng đến một vị giác ngộ, mình nhập được vào hạnh nguyện của vị ấy và đạt đến sự tương ưng.",

    "Còn trong đời sống hằng ngày khi vẫn mang thân phàm, sống cuộc đời phàm, người tu phải không ngừng nuôi dưỡng tâm Bồ-đề và hạnh nguyện. Thời nay có nhiều người hay nói về tánh, về kiến tánh, nhưng lại không sống đúng với điều đó. Người thực sự đã chứng vào tánh là người sống thản nhiên, tự tại, luôn nuôi dưỡng hạnh nguyện của mình, chứ không phải tự đắc cho rằng mình đã thấy tánh rồi sống buông thả, bạt mạng.",

    "Người thấy tánh là người như như bất động — không còn mang tâm cầu cạnh vào thế gian, không chấp vào tháp miếu hay hình thức bên ngoài, mà an trú trong tâm Bồ-đề và quay về sửa chính bản thân mình. Thấy tánh là một chuyện, nhưng tịnh hóa tâm phàm lại là chuyện khác; thấy tánh chỉ mới là tâm đạo đã nhìn ra con đường rốt ráo để đi, còn khi trở về với thân này vẫn còn tham sân si. Bởi vậy, sau khi thấy đường rồi, người tu phải quay trở lại va chạm với các pháp sanh diệt để mài giũa, sửa đổi cho rốt ráo, giữ cho tánh giác không bị mờ đi.",

    "Đừng bận tâm những chuyện bên ngoài, cốt yếu là sửa cái tâm của chính mình. Khi biết vận hành pháp và vận dụng thiên địa, người tu mượn năng lượng linh khí trời đất nạp vào để nuôi dưỡng cơ thể và vận chuyển khí lực. Tuy nhiên, hành trì để tích lũy phước báu thì đồng thời phải biết tiết chế dục vọng. Dục vọng vốn không phải là điều xấu vì đó là quy luật tự nhiên của trời đất, chuyện vợ chồng là đạo phục vụ cho đời sống, nhưng người tu luyện phải giữ sự chừng mực, thuận theo tự nhiên, không phóng túng buông lung.",

    "Trong thời kỳ sắp tới còn nhiều biến động, hỗn độn, người tu không nên chạy theo làm những việc lớn lao ngoài đời mà nên an phận tu tập, làm công việc chân chính, giữ lòng nhẫn nại để bước qua thử thách. Khi làm việc lợi lạc cho chúng sanh, tất yếu sẽ phải chịu một phần nghiệp gánh thay và có những lực lượng tà khí chống phá. Đừng để tâm bận lòng vì chúng; hãy cứ đến với chúng sanh bằng tâm từ bi. Các tầng năng lượng trong vũ trụ vận hành theo sự chiêu cảm: khởi tâm từ bi thì chiêu cảm sự hộ trì của chư Phật, còn khởi tâm tham sân si thì tự chiêu cảm tà ma. Hiểu được quy luật đó rồi thì cứ mặc kệ sự quấy phá, an tâm mà lo việc tu học và đạo tràng.",

    "Trong đạo tràng cần biết nương tựa, hỗ trợ lẫn nhau, đặc biệt là quan tâm nâng đỡ những người có hoàn cảnh khó khăn, cha mẹ già yếu, để đạo tràng thực sự trở thành nơi ấm áp cho đại chúng tu học. Với những người mới bước vào đạo có tâm sơ khởi, rất đáng được tán thán và dùng phương tiện để chuyển hóa dần dần giúp họ hiểu rõ cách tu; tuy nhiên, giá trị cốt lõi của người tu vẫn là sự bền bỉ giữ vững tâm cầu đạo qua năm tháng dài và nhiều sóng gió.",

    "Khi cùng nhau làm Phật sự trong đạo tràng, cần đặc biệt giữ gìn tôn ti trật tự và sự tôn trọng đối với các thế hệ đi trước. Đừng thấy những người đi sau năng nổ, giỏi giang, có tiền bạc hay xốc vác làm được nhiều việc mà xem nhẹ thứ tự lớp lang. Người đi sau đôi khi mang tinh thần ngoài đời, nghĩ rằng đóng góp nhiều thì được trọng vọng nhiều; thực chất sự cống hiến ấy là phước riêng của họ, còn công đức của những người âm thầm phụng sự phía sau lại càng lớn hơn nhiều. Đạo tràng tuyệt đối không được để xảy ra tình trạng so bì, phân bì hay trọng người có tiền. Làm việc lớn trong đạo tràng phải biết thưa hỏi, giữ được sự bình đẳng và dung hòa nhưng vẫn trọn vẹn tôn ti trật tự.",

    "Trong cuộc sống, khổ mới dễ tu, còn đầy đủ quá lại rất khó tu. Mọi phước lộc, vật chất đều vận hành thuận theo nhân quả, phước nghiệp và đúng quy trình của nó, không thể cưỡng cầu. Người đã đủ đầy phước báu sẽ không còn chạy theo vật chất nữa; chỉ cần hết lòng lo phụng sự Tam Bảo và hướng về chúng sanh thì không bao giờ sợ thiếu thốn, cứ thả lỏng tâm rồi mọi sự sẽ tự nhiên đến vào đúng thời điểm.",

    "Khép lại buổi khai thị bằng câu thần chú Chuẩn Đề: Nam mô tát đa nẫm tam miệu tam bồ đề cu chi nẫm đát điệt tha: Úm chiết lệ chủ lệ chuẩn đề ta bà ha."
]

def main():
    base_27 = "TROLYTHIEN/13_CHUYEN_GHI_AM/Ket_qua/27.11"
    base_root = "TROLYTHIEN/13_CHUYEN_GHI_AM/Ket_qua"

    for folder in [base_27, base_root]:
        # Bản liền mạch 1
        d1 = os.path.join(folder, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.docx")
        t1 = os.path.join(folder, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_214655.txt")
        create_formatted_docx(TITLE_1, SUB_1, PARA_1, d1, is_structured=False)
        save_text_file("\n\n".join(PARA_1), t1)

        # Bản liền mạch 2
        d2 = os.path.join(folder, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.docx")
        t2 = os.path.join(folder, "Phap_Thoai_Mat_Tong_Lien_Mach_261127_223511.txt")
        create_formatted_docx(TITLE_2, SUB_2, PARA_2, d2, is_structured=False)
        save_text_file("\n\n".join(PARA_2), t2)

    print("DONE updating seamless transcripts!")

if __name__ == "__main__":
    main()
