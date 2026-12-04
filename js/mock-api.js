/* =====================================================================
 * 미리보기 전용: 파파야 io 서버(json.do) 호출을 가로채 mock-data.js 로 응답합니다.
 * 실서비스 템플릿에서는 이 파일과 mock-data.js 를 빼면 원본과 동일하게 동작합니다.
 * ===================================================================== */
(function ($) {
  var M = window.WR_WHEEL_MOCK, P = M.preview;
  var q = location.search;
  if (/[?&]login=0/.test(q)) P.login = false;
  if (/[?&]login=1/.test(q)) P.login = true;

  // 템플릿이 읽는 로그인 전역값
  window.isLogin = P.login ? "1" : "0";
  window.userid = P.login ? P.userID : "";

  var info = M.RandomEventInfo[0];
  var state = { balance: P.balance, free: P.freeSpin ? 0 : 1, count: 0 };

  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function nowStr() {
    var d = new Date();
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) + " " + pad(d.getHours()) + ":" + pad(d.getMinutes()) + ":" + pad(d.getSeconds()) + ".0";
  }
  if (P.startNow && nowStr() < info.EventStartDT) info.EventStartDT = "2000-01-01 00:00:00.0";

  var OK = [{ IsException: false, Description: "OK", Code: "10000", Location: "DataBase" }];
  function err(code, desc) { return { ResultCode: [{ IsException: false, Description: desc, Code: code }] }; }

  function pick() {
    var items = M.RandomEventItemInfo, sum = 0, i;
    for (i = 0; i < items.length; i++) sum += items[i].EventItemRate;
    var r = Math.random() * sum;
    for (i = 0; i < items.length; i++) { r -= items[i].EventItemRate; if (r < 0) return items[i]; }
    return items[items.length - 1];
  }

  var handlers = {
    "Service.Event.ext_GetRandomEventInfo": function () {
      return { ResultCode: OK, RandomEventInfo: [info], RandomEventItemInfo: M.RandomEventItemInfo, ServerTime: [{ ServerTime: nowStr() }] };
    },
    "Service.Event.ext_GetRandomEventResult": function () {
      return { ResultCode: OK, Attendance: [{ Balance: state.balance, FreeParticipation: state.free, ParticipationCount: state.count }] };
    },
    "Service.Event.ext_SetRandomEventUser": function () {
      if (state.free === 0) state.free = 1;
      else {
        if (state.count >= info.LimitPerDay) return err("30020", "Daily limit reached.");
        if (state.balance < info.Price) return err("30030", "Not enough balance.");
        state.balance -= info.Price;
        state.count += 1;
      }
      var it = pick();
      return { ResultCode: OK, PurchaseItemInformation: [{
        Balance: state.balance, ItemCode: it.EventItemCode, ItemCount: it.EventItemCount, ItemDuration: it.EventItemExpiry,
        ParticipationCount: state.count, Rate: it.EventItemRate, RegDate: nowStr(), UNID: 0, UserID: window.userid
      }] };
    }
  };

  var realAjax = $.ajax;
  $.ajax = function (opt) {
    var cm = opt && opt.data && opt.data.cm;
    if (!opt || !/json\.do/.test(opt.url || "") || !handlers[cm]) return realAjax.apply(this, arguments);
    var d = $.Deferred();
    setTimeout(function () { d.resolve(handlers[cm](opt.data)); }, 150);
    return d.promise();
  };
})(jQuery);
