(function () {
  // Email link is assembled here so the address is not in the page source as plain text.
  var mail = document.getElementById("email");
  if (mail) {
    var addr = mail.dataset.user + "@" + mail.dataset.host;
    mail.href = "mailto:" + addr;
    mail.textContent = addr;
  }

  // BibTeX buttons: show the citation under the paper and copy it to the clipboard.
  document.querySelectorAll(".bib-btn").forEach(function (button) {
    var box = button.closest(".pub-body").querySelector(".bib");
    button.addEventListener("click", function () {
      box.hidden = !box.hidden;
      button.setAttribute("aria-expanded", String(!box.hidden));
      if (box.hidden || !navigator.clipboard) return;
      navigator.clipboard.writeText(box.textContent).then(function () {
        button.textContent = "Copied";
        setTimeout(function () { button.textContent = "BibTeX"; }, 1600);
      }, function () {});
    });
  });
})();
