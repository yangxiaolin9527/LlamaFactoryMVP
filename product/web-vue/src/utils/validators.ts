import type { Rule } from 'ant-design-vue/es/form'

export const positiveNumberValidator: Rule = {
  validator: (_rule, value: number) => {
    if (value != null && value <= 0) {
      return Promise.reject('Must be a positive number')
    }
    return Promise.resolve()
  },
}

export const requiredValidator = (label: string): Rule => ({
  required: true,
  message: `${label} is required`,
})
