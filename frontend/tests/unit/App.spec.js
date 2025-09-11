/* global describe, it, expect */
import { shallowMount } from '@vue/test-utils'
import App from '@/App.vue'

describe('App.vue', () => {
  it('renders properly', () => {
    const wrapper = shallowMount(App)
    expect(wrapper.exists()).toBe(true)
  })

  it('has the correct title', () => {
    const wrapper = shallowMount(App)
    expect(wrapper.find('h1').text()).toBe('🚀 Crypto Dashboard')
  })
})
