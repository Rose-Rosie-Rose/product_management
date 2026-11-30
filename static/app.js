const deleteForm = document.querySelector("#delete-product-form");

deleteForm?.addEventListener("submit", (event) => {
  const confirmed = window.confirm(
    "정말 삭제하시겠습니까? 되돌릴 수 없습니다.",
  );

  if (!confirmed) {
    event.preventDefault();
  }
});
