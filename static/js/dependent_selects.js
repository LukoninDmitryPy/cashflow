/**
 * Зависимые select: тип → категория → подкатегория.
 */
async function fetchOptions(url) {
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error('Не удалось загрузить справочник');
    }
    return response.json();
}

function fillSelect(select, items, selectedId, allowEmpty) {
    const current = selectedId || select.value;
    select.innerHTML = '';

    if (allowEmpty) {
        const empty = document.createElement('option');
        empty.value = '';
        empty.textContent = '---------';
        select.appendChild(empty);
    }

    items.forEach(function (item) {
        const option = document.createElement('option');
        option.value = item.id;
        option.textContent = item.name;
        if (String(item.id) === String(current)) {
            option.selected = true;
        }
        select.appendChild(option);
    });
}

function initDependentSelects(config) {
    const typeSelect = document.getElementById(config.typeSelectId);
    const categorySelect = document.getElementById(config.categorySelectId);
    const subcategorySelect = document.getElementById(config.subcategorySelectId);
    const allowEmpty = Boolean(config.allowEmpty);

    if (!typeSelect || !categorySelect || !subcategorySelect) {
        return;
    }

    async function reloadCategories(keepSelection) {
        const typeId = typeSelect.value;
        if (!typeId) {
            fillSelect(categorySelect, [], null, true);
            fillSelect(subcategorySelect, [], null, true);
            return;
        }
        const selected = keepSelection ? categorySelect.value : null;
        const items = await fetchOptions('/api/options/categories/?transaction_type=' + typeId);
        fillSelect(categorySelect, items, selected, allowEmpty);
        await reloadSubcategories(keepSelection);
    }

    async function reloadSubcategories(keepSelection) {
        const categoryId = categorySelect.value;
        if (!categoryId) {
            fillSelect(subcategorySelect, [], null, allowEmpty);
            return;
        }
        const selected = keepSelection ? subcategorySelect.value : null;
        const items = await fetchOptions('/api/options/subcategories/?category=' + categoryId);
        fillSelect(subcategorySelect, items, selected, allowEmpty);
    }

    typeSelect.addEventListener('change', function () {
        reloadCategories(false);
    });
    categorySelect.addEventListener('change', function () {
        reloadSubcategories(false);
    });

    // При открытии формы подтягиваем актуальные списки, сохраняя выбранные значения.
    reloadCategories(true).catch(console.error);
}
