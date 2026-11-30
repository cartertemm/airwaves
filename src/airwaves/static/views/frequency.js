import { el, mount } from 'audiogame-utils'

export function frequencyScreen(root, { radio, speak, onDone }) {
	const input = el('input', { id: 'frequency', type: 'text', autocomplete: 'off', autoFocus: true, value: radio.status ? String(radio.status.freq_mhz) : '' })
	const form = el(
		'form',
		{
			onSubmit: event => {
				event.preventDefault()
				const frequency = input.value.trim()
				if (!/^g?[\d.]+$/i.test(frequency)) {
					speak('Type a frequency in MHz, like 97.9, or a GMRS channel, like g16.')
					input.select()
					return
				}
				onDone()
				radio.tune(frequency)
			},
		},
		el('label', { for: 'frequency', text: 'Frequency in MHz, or GMRS channel (g1 to g22)' }),
		input,
		el('button', { type: 'submit', class: 'action', text: 'Tune' }),
	)
	mount(root, [
		el('main', { class: 'sheet' }, el('div', { class: 'sheet-head' }, el('h1', { text: 'Frequency' }), el('button', { type: 'button', text: 'Close', onClick: onDone })), form),
	])
	input.select()
}
