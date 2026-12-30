import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import OdciBrandStatement from './OdciBrandStatement.vue'

describe('OdciBrandStatement', () => {
  it('shows its default brand message on one line', () => {
    const wrapper = mount(OdciBrandStatement)

    expect(wrapper.get('.odci-brand-statement').text()).toBe('Discover trusted data')
  })
})
