<div class="hz12" id="hz">
  <ol class="hz12-steps" id="hzSteps" aria-label="진행 순서">
    <li class="on" data-step="1"><i>1</i><span>텍스트 입력</span></li>
    <li data-step="2"><i>2</i><span class="f">AI 작성률 검사</span><span class="s">검사</span></li>
    <li data-step="3"><i>3</i><span class="f">AI 작성률 낮추기</span><span class="s">낮추기</span></li>
  </ol>
  <div class="hz12-card">
    <div class="hz12-in" id="hzIn">
      <div class="hz12-drop" id="hzDrop">
        <label class="k-sr" for="hzText">검사하거나 개선할 글</label>
        <textarea id="hzText" maxlength="200000" spellcheck="false" placeholder="검사하거나 개선할 글을 입력해 주세요"></textarea>
        <div class="hz12-empty" id="hzEmpty">
          <button type="button" class="hz12-up" id="hzPick">{{ico:upload}}<span>파일 올리기</span></button>
          <p class="dnd">또는 여기로 끌어다 놓으세요</p>
          <p class="fmt">한글(HWP, HWPX), 워드(DOCX), PDF, 텍스트</p>
        </div>
        <div class="hz12-over" aria-hidden="true">{{ico:upload}}<span>놓으면 글을 꺼내 옵니다</span></div>
        <div class="hz12-busy" id="hzBusy" hidden><span class="ds-spin" aria-hidden="true"></span><span id="hzBusyT">파일에서 글을 꺼내는 중</span></div>
      </div>
      <input type="file" id="hzFile" class="k-sr" tabindex="-1" aria-hidden="true" aria-label="파일 올리기" accept=".hwp,.hwpx,.docx,.pdf,.txt,.md,text/plain,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document">
      <div class="hz12-bar">
        <div class="hz12-file" id="hzFileChip" hidden></div>
        <div class="hz12-ex" id="hzEx" role="group" aria-label="예시 글로 해 보기"><span>예시</span><button type="button" data-ex="thesis">논문</button><button type="button" data-ex="journal">학술지</button><button type="button" data-ex="report">대학 과제</button><button type="button" data-ex="grad">대학원 과제</button><button type="button" data-ex="essay">자기소개서</button></div>
        <span class="hz12-cnt"><b id="hzCount">0</b>자<span class="lim" id="hzLimit"> / 무료 검사 20만 자까지</span></span>
      </div>
    </div>
    <div class="hz12-sum" id="hzSum" hidden></div>
    <div class="hz12-go" id="hzGo">
      <button class="k-btn k-btn-p k-btn-lg hz12-run" type="button" id="hzCheck">{{ico:search}}<span id="hzChkL">무료 AI 작성률 검사</span><em class="hz7-pill" id="hzChkTag" hidden></em></button>
      <button class="k-btn k-btn-l k-btn-lg hz12-run2" type="button" id="hzPro" hidden>{{ico:pen}}<span>AI 작성률 낮추기<small>자연스러운 문장으로 변환</small></span><em class="hz7-pill" id="hzProTag"></em></button>
      <p class="hz12-note" id="hzNote">{{ico:lock}}<span>가입 없이 무료 · 글과 파일은 저장하지 않습니다</span></p>
      <div class="hz7-pass hz12-pass" id="hzPass" aria-live="polite"></div>
    </div>
  </div>
  <p class="k-sr" id="hzStat" role="status" aria-live="polite"></p>
  <div class="hz12-out" id="hzOut"></div>
</div>

<dialog class="hz7-dlg hz18-dlg" id="hzBuy" aria-labelledby="hzBuyT">
  <form method="dialog" class="hz7-dlg-x"><button type="submit" aria-label="닫기">{{ico:x}}</button></form>
  <div class="hz7-dlg-b" id="hzBuyBody">
    <p class="hz18-k">{{ico:fingerprint}}AIMarker 토큰 충전</p>
    <h2 id="hzBuyT">AI 작성률 낮추기 · 토큰 충전</h2>
    <p class="hz13-unit"><b>월 구독 없이 한 번 충전</b><span>충전 후 바로 시작하세요. 반복할수록 AI 작성률을 극한으로 낮출 수 있습니다.</span></p><style>@media (max-width:540px){body .hz7-dlg .hz18-packs .pr s+small{display:none}}</style>
    <p class="hz12-need" id="hzBuyNeed" hidden></p>
    <form id="hzBuyForm" novalidate>
      <fieldset class="hz7-to" hidden></fieldset>
      <fieldset class="hz7-prod hz18-packs"><legend class="sr">충전할 토큰</legend>
        <label><input type="radio" name="product" value="lt"><span><b class="nm">라이트</b><b class="tk">100<small>토큰</small></b><b class="pr">9,900원<small>토큰당 99원</small></b><small class="ds">레포트 검사와 휴머나이징 약 10페이지</small></span></label>
        <label><input type="radio" name="product" value="pl"><span><b class="nm">플러스</b><b class="tk">350<small>토큰</small></b><b class="pr">19,900원<small>토큰당 약 57원</small></b><small class="ds">레포트 검사와 휴머나이징 약 35페이지</small></span></label>
        <label class="best"><input type="radio" name="product" value="pr" checked><span><i class="tg">추천 요금제</i><b class="nm">프로</b><b class="tk">1,000<small>토큰</small></b><b class="pr">39,900원<small>토큰당 약 40원</small></b><i class="hz17-sv">플러스 대비 이용 단가 30% 절감</i><small class="ds">논문 검사와 휴머나이징 약 100페이지</small></span></label>
        <label class="top"><input type="radio" name="product" value="mx"><span><i class="tg top">최대 할인 혜택</i><b class="nm">맥스</b><b class="tk">2,000<small>토큰</small></b><b class="pr">69,900원<small>토큰당 약 34원</small></b><i class="hz17-sv">플러스 대비 이용 단가 약 40% 절감</i><small class="ds">논문 검사와 휴머나이징 약 250페이지</small></span></label>
        <p class="hz20-pg">페이지 수는 1페이지 약 1,200자 기준</p>
      </fieldset>
      <div class="hz19-fb" id="hzBuyFb" hidden>
        <div class="field"><label for="hzBuyMail">토큰 코드와 결제 안내를 받을 이메일 <em>필수</em></label><input class="inp" id="hzBuyMail" name="contact" type="email" inputmode="email" autocomplete="email" maxlength="80" placeholder="name@example.com"></div>
        <p class="hz7-dlg-n" id="hzBuyNote"></p>
        <p class="hz7-dlg-n">이메일은 주문 처리와 코드 · 결제 안내에만 씁니다(<a href="{{root}}privacy/" target="_blank" rel="noopener">개인정보처리방침</a>).</p>
      </div>
      <input class="hp" name="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
      <button class="btn btn-p btn-l hz19-go" type="submit"><span>성균관컨설팅에서 결제하기</span>{{ico:arrow}}</button>
      <div class="hz19-gate" id="hzBuyPay"></div>
      <p class="msg" role="status"></p>
      <p class="hz7-dlg-n hz19-legal"><span id="hzBuyAmt"></span>운영 성균관컨설팅(사업자등록번호 272-32-01885) · <a href="{{root}}terms/#pass" target="_blank" rel="noopener">이용약관</a> · 문의 contact@skkc.co.kr</p>
    </form>
  </div>
</dialog>

<dialog class="hz7-dlg" id="hzCode" aria-labelledby="hzCodeT">
  <form method="dialog" class="hz7-dlg-x"><button type="submit" aria-label="닫기">{{ico:x}}</button></form>
  <div class="hz7-dlg-b">
    <h2 id="hzCodeT">토큰 코드 등록</h2>
    <form id="hzCodeForm" novalidate>
      <div class="field"><label for="hzCodeIn">메일로 받은 16자리 코드</label><input class="inp hz7-code-in" id="hzCodeIn" name="code" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="24" placeholder="XXXX-XXXX-XXXX-XXXX"></div>
      <button class="btn btn-p btn-l" type="submit">토큰 코드 등록</button>
      <p class="msg" role="status"></p>
      <p class="hz7-dlg-n">코드는 이 브라우저에만 저장됩니다. 다른 기기에서는 코드를 다시 넣어 주세요. 예전에 산 이용권 코드도 여기에 넣습니다.<span class="twa-hide"> 코드가 없나요? <button type="button" class="hz7-link" data-buy="best">토큰 충전</button></span><span class="twa-only"> 앱에서는 토큰을 충전하지 않습니다.</span></p>
    </form>
  </div>
</dialog>
