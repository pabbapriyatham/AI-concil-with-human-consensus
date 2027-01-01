import { useId, useMemo, useState } from 'react';
import { CATEGORIES, splitTyped, suggestQuestions } from '../suggestions/suggest';
import './QuestionInput.css';

/** Question textarea with a category filter and suggestions that update on every keystroke. */
export default function QuestionInput({ id, value, onChange, onKeyDown, placement = 'below', ...textareaProps }) {
  const listId = useId();
  const [category, setCategory] = useState(null);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const suggestions = useMemo(() => suggestQuestions(value, category), [value, category]);
  const visible = open && !textareaProps.disabled && suggestions.length > 0;
  const selected = CATEGORIES.find(item => item.id === category);
  const focusInput = () => document.getElementById(id)?.focus();

  function choose(question) {
    onChange(question);
    setOpen(false); setActive(-1);
    focusInput();
  }
  function chooseCategory(next) {
    setCategory(next); setActive(-1); setOpen(true);
    focusInput();
  }
  function handleKeyDown(event) {
    if (visible && !event.nativeEvent.isComposing) {
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        const step = event.key === 'ArrowDown' ? 1 : -1;
        // -1 means "back in the text box", so the arrows pass through it when they loop.
        setActive(current => (current + 1 + step + suggestions.length + 1) % (suggestions.length + 1) - 1);
        return;
      }
      if (event.key === 'Enter' && !event.shiftKey && active >= 0) {
        event.preventDefault();
        choose(suggestions[active].question);
        return;
      }
      if (event.key === 'Escape') {
        event.preventDefault();
        setOpen(false); setActive(-1);
        return;
      }
    }
    onKeyDown?.(event);
  }

  return <div className={`question-input ${placement}`}>
    <div className="category-chips" role="group" aria-label="Question category">
      {[{ id: null, label: 'All' }, ...CATEGORIES].map(item => <button key={item.label} type="button"
        aria-pressed={category === item.id} disabled={textareaProps.disabled} onClick={() => chooseCategory(item.id)}>{item.label}</button>)}
    </div>
    <div className="question-field">
      <textarea {...textareaProps} id={id} value={value} autoComplete="off"
        aria-autocomplete="list" aria-controls={visible ? listId : undefined}
        aria-activedescendant={visible && active >= 0 ? `${listId}-${active}` : undefined}
        onChange={event => { onChange(event.target.value); setOpen(true); setActive(-1); }}
        onKeyDown={handleKeyDown} onBlur={() => { setOpen(false); setActive(-1); }} />
      {visible && <ul id={listId} role="listbox" aria-label="Suggested questions" className="suggestion-list">
        {suggestions.map((item, index) => <li key={item.id} id={`${listId}-${index}`} role="option" aria-selected={index === active}
          ref={index === active ? node => node?.scrollIntoView({ block: 'nearest' }) : undefined}
          onMouseDown={event => event.preventDefault()} onClick={() => choose(item.question)}>
          <span>{splitTyped(item.question, value).map((part, i) => part.typed ? <span key={i} className="typed">{part.text}</span> : part.text)}</span>
          <em>{item.categoryLabel} · {item.topic}</em>
        </li>)}
      </ul>}
    </div>
    <p className="visually-hidden" role="status">{visible ? `${suggestions.length} suggested questions. Use the arrow keys to choose.` : ''}</p>
    {selected?.professional && <p className="category-note">For decision support only. A qualified professional should check the answer before anyone acts on it.</p>}
  </div>;
}
